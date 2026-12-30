# GitHub Actions CI 落点设计（L1 功能门 / L2L3 性能门 / D6 重测）

| 字段 | 内容 |
|---|---|
| 编号 | **CI-DESIGN-001 v0.3** |
| 日期 | 2026-12-27（v0.2 更新于 2026-12-28；v0.3 更新于 2026-12-30） |
| 状态 | **已端到端跑通**：托管侧 L1 首跑即绿（12/12）；自建侧 `VENI-perf` 冷机全绿（L1 34/34、L2 9/9、L3 3/3、D6 ADJUST）。剩余未验证项见 §9 |
| 依据 | ADR-005 v1.4 §5.3/§5.4（V5 落点与取数）、PERF-GATE-001 §2（三层门）、S14 GDD §4.7、DEF-02 |
| 关联 | `code/ci/gate.py`、`code/ci/measure_d6.py`、`code/ci/check_env.ps1`、`.github/workflows/ci-l1.yml`、`.github/workflows/ci-perf.yml`、`code/godot/tools/run_spikes_release.ps1` |

## 1. 为什么不是"一个 CI 把门全判了"

平台定了 GitHub Actions，但**门不是一种东西**，落点必须分开：

| 层 | 判什么 | 有效条件 | 落点 |
|---|---|---|---|
| **L1 功能** | digest 逐位相等、4 套规模、判定 37 向量、golden 94 向量 | 无（与机器无关） | GitHub 托管 `ubuntu-latest` |
| **L2 绝对值** | S14 全链路 ≤ 60 s、峰值内存 ≤ 512 MB | 需「下界机器」；热机只会更慢 → 热机过 ⇒ 冷机过 | 自建 `[self-hosted, windows, x64, perf]`（现成那台 i7-8750H） |
| **L3 比值/尾延迟** | p99、加速比 | **必须 COLD** | 同上，且探针须判 COLD |

**GitHub 托管 runner 不能判 L3，这是硬约束不是偏好**：托管 runner 是共享 VM（`ubuntu-latest` 4 vCPU），CPU 型号、频率策略、邻居负载全不固定。本机已实测的同类效应就有两个量级证据 —— 热降频使整机慢 **1.84×**，探针两次相隔 6 s 相差 **1.44×**。在这种机器上判 p99，FAIL 无法区分「代码慢」与「邻居吵」，**判了也不作数**。

同理托管 runner 也不适合判 L2：4 vCPU 少于目标 8 核，且被限流。可以做"烟测"但不能当门。

## 2. 文件与职责

| 文件 | 职责 | 触发 |
|---|---|---|
| `.github/workflows/ci-l1.yml` | Python 内核三件（golden / 判定核心 / 枚举器）+ Godot 功能套件（editor 构建）+ L1 判定 | push main / PR / 手动 |
| `.github/workflows/ci-perf.yml` | 环境自检 → 探针 → 导出 release → N 轮 → L1/L2/L3 判定 → D6 重测 → 归档 | 夜间 18:00 UTC（=02:00 CST）/ 手动（可传轮数、套件、重建基线） |
| `code/ci/gate.py` | **三层门的唯一判定实现**（本地与 CI 同一条命令） | — |
| `code/ci/measure_d6.py` | D6 重测：公式值 vs 实测最优 vs 余量 → `KEEP / ADJUST / REOPEN-D7` | — |
| `code/ci/check_env.ps1` | 环境自检（Godot / 模板 / Python / 产物 / 探针基线 / 电源方案 / CPU），人读表格 + `-Json` 机读 | 跑批前、换机器时、本地排障 |

判定收口到 `gate.py` 的理由：阈值原本散在 ADR-005 / S14 GDD / 复测报告三处，CI 里再写一遍就是第四个真相源，迟早不一致。

## 3. 门脚本口径（可复算，无主观项）

### 3.1 gate.py

| 断言 | 判据 | 依据 |
|---|---|---|
| L1-DIGEST | `digest_serial == e3ee3ffe…8766`（Python 参考实现） | S14 §5.2 / SPIKE-ENUM-001 |
| L1-BYTES / L1-LINES | `29,927,065 B` / `1,224,561` | 同上 |
| L1-PERLEN / L1-SCALE | 逐线长 `11,121,1331,14641,137926,1070531`；4 套规模 | GDD §4.2 |
| L1-JUDGE | spike6 `verdict=PASS` 且 `vectors=37` | S14-JUDGE-001 |
| L1-GOLDEN | `verdict=PASS` 且 `vector_calls=94` | 规则内核 |
| L2-TIME | `spike5.best_total_s + spike4.extrapolated_46_s ≤ 60` | S14 §4.7 |
| L2-MEM | 峰值常驻内存 ≤ 512 MB（**进程外实测**，见 §5） | S14 §4.7 |
| L3-STATE | 探针 `ratio ≥ 0.80` | PERF-GATE-001 §3 |
| L3-尾延迟 | spike2 / spike3 多数轮次 PASS（阈值仍在套件内，不重复定义） | ADR-005 纪律 3 |

**三种退出码分开**：`0 PASS` / `1 FAIL` / `2 INCONCLUSIVE`。`2` 不算过 —— 例如探针 UNUSABLE（有别的负载抢 CPU）时 FAIL 不可信，gate 会把它降级成 INCONCLUSIVE 而不是当成通过；非 COLD 时 L3 的结论直接**作废**（INVALID ≠ FAIL，重跑即可，不是代码问题）。

### 3.2 measure_d6.py

| 量 | 定义 |
|---|---|
| 实测最优并行度 | 各 worker 数中**墙钟中位**最小者（D6 原文即"绝对时间优先"） |
| 平台期起 | 墙钟 ≤ 1.05×最优 的**最小** worker 数（尾延迟优先时选它） |
| 余量 | `60 / extrapolated_46_s`；< 1.5× 触发 `REOPEN-D7`（重新考虑 GDExtension） |
| 结论 | `KEEP`（公式=实测）/ `ADJUST`（不等）/ `REOPEN-D7`（余量不足） |

只用 `inline` 模式定结论 —— 那是 D4 规定的正式路径（先内联、后并行）。

## 4. 本机首测结果（真实数据，非示例）

| 门 | 结果 | 关键数字 |
|---|---|---|
| L1（release，3 轮 × 12 断言） | **34/34 PASS** | digest 逐位相同、4 套规模全对 |
| L2（2 轮） | **6/6 PASS** | 1.380+16.266=17.65 s（余量 3.40×）、1.260+12.136=13.40 s（4.48×）；峰值内存 **71.4 MB** |
| D6 重测 | **ADJUST** | 公式 `max(2,min(8,6))=6`，实测最优 **8**；余量 3.69× |

> L2 的 17.65 s 是**连续跑批的热态**数字（探针未开），冷机口径是 9.6 s / 余量 6.3×。两者都远在 60 s 之内，结论一致。

### 4.1 由此发现的 DEF-02（D6 公式自相矛盾）

D6 正文写「8 worker 绝对耗时最优」，公式却是 `max(2, min(8, 物理核数))` —— 在 6 物理核机器上只能得 6。**公式和它自己引用的数据矛盾**，之前没人发现是因为没人真的按公式算过。

两条候选修订（`min(8, 逻辑核数)` / `min(8, ceil(物理核×1.25))`）在本机都得 8，与实测一致；但**定稿必须在目标 CI 机器上取数**，不能用本机代替。已登记进 ADR-005 §5.3 与本文件，D6 正文暂不改。

## 5. 顺手闭合的两个真缺陷

### 5.1 内存门从"永远 SKIP"变成真判

原来 release 构建 `OS.get_static_memory_usage()` 取不到值（`mem_delta_mb` 恒为 0），S14 的「≤512 MB」门只能 SKIP —— 等于没门。

改为**进程外实测峰值常驻内存**，写 `mem_peak.json` 进每轮目录，gate 优先读它：

| 平台 | 手段 | 性质 |
|---|---|---|
| Linux | `/usr/bin/time -v` → `Maximum resident set size` | **精确**（内核记账） |
| Windows | `WorkingSet64` @10 Hz 采样取极大 | 近似（`PeakWorkingSet64` 进程退出后读不到，实测返回空） |

首测 **71.4 MB**（release，spike5），远低于 512 MB。

### 5.2 `--out-dir` 相对路径会让报告静默丢失

`-OutRoot` 传相对路径时，导出物的 `--out-dir` 被解析成相对自身 CWD，报告**静默落到** `%APPDATA%\Godot\app_userdata\Zhizhou Spike Harness\`，跑批器只看到 `NO_REPORT`。已强制 `GetFullPath` 绝对化。这个坑很危险：它不报错，只是让你以为套件没产出。

## 6. 仓库 bootstrap（一次性；本机未装 git）

本机 `git` 不可用（`git` 未安装/未入 PATH），所以以下步骤需要先装 Git for Windows，再由你执行或让我代跑：

```powershell
winget install --id Git.Git -e
cd C:\Users\13654\Desktop\织咒_项目成果_2026-12-25
git init -b main
git add -A
git commit -m "chore: Phase 3 设计基线 + spike 夹具 + CI 门"
git remote add origin https://github.com/<账号>/<仓库>.git
git push -u origin main
```

注意：仓库是**私有还是公开**决定成本 —— 私有仓库每月 2000 分钟免费额度（Linux 1× 计费），本仓库 L1 单次约 5–8 分钟，够跑 250+ 次/月；公开仓库不限分钟。**两种都要自建 runner 才能跑 L2/L3**（自建 runner 不消耗额度）。

## 7. 自建 runner 注册（L2/L3 的唯一合规落点）

**已定：用现成那台 Windows 机器**（i7-8750H / 6 物理核 / 12 线程），不新采购。这也正好是我**真正验证过**的那条路径（Windows 导出 + 峰值内存采样 + 探针）。

代价必须说清：它是**下界机器**（移动版、有功耗墙，实测整机热降频 1.84×）。所以：
- L2 判得更严（本机过 ⇒ 8 核目标机必过），这是好事；
- L3 只在探针 COLD 时有效，夜里跑批 + 电源高性能 + 不用这台机器干别的，是可接受的日常口径。

### 7.1 注册（Windows）

```powershell
# 在 GitHub 仓库 Settings → Actions → Runners → New self-hosted runner 取 token
mkdir C:\actions-runner; cd C:\actions-runner
curl.exe -o actions-runner-win-x64.zip -L https://github.com/actions/runner/releases/download/v2.319.1/actions-runner-win-x64-2.319.1.zip
Expand-Archive -Path actions-runner-win-x64.zip -DestinationPath . -Force
.\config.cmd --url https://github.com/<账号>/<仓库> --token <TOKEN> `
  --labels windows,x64,perf --name perf-win-01 --work _work --unattended
.\svc.cmd install        # 装成 Windows 服务（需管理员 PowerShell），重启不掉线
.\svc.cmd start
```

### 7.2 机器侧设置（直接影响 L3 是否可信）

```powershell
powercfg /setactive SCHEME_MIN                     # 高性能（平衡方案会提早降频）
powercfg /change standby-timeout-ac 0              # 插电不休眠
powercfg /change monitor-timeout-ac 10
# 跑批期间不要开游戏/编译/视频会议；Windows Update 建议设活动时间避开跑批窗口
```

### 7.3 首次冷机基线（必须人工做一次）

```powershell
# 开机后静置 ≥10 min，再建基线；否则基线建在热态上，之后每次都会误报 "COLD"
pwsh -File code\godot\tools\heat_probe.ps1 -Rebaseline
pwsh -File code\ci\check_env.ps1                   # 应 6–7 项全 OK（电源方案须 OK）
```

### 7.4 换到别的机器

不改 workflow，只改仓库变量：

```
Settings → Secrets and variables → Actions → Variables → PERF_RUNNER_LABELS
  Windows：["self-hosted","windows","x64","perf"]
  Linux  ：["self-hosted","linux","x64","perf"]
```

`ci-perf.yml` 的 `runs-on` 读这个变量，缺省即 Windows 三标签。Linux 分支的跑批器代码已写好（模板路径 `/usr/bin/time -v` `/x86_64` 产物名），但**本机无从验证**，见 §9。

## 8. 首次运行前的 checklist

- [ ] 装 git → `git init` → 推远端（§6）
- [ ] 推上去后先看 **L1 workflow** 是否绿（它只用托管 runner，推完立刻就能验证 CI 本身对不对）
- [ ] 注册自建 runner（§7），标签必须是 `linux,x64,perf`
- [ ] 在自建机上跑一次 `heat_probe.ps1 -Rebaseline`（冷机）
- [ ] 手动 dispatch 一次 `ci-perf.yml`（轮数 3），看 L2/L3 与 D6 三份输出
- [ ] 拿到目标机的 D6 数据后，回来定 DEF-02 的二选一（改 D6 正文）

## 9. 已验证 / 未验证（诚实清单）

**2026-12-30 更新：除 Linux 分支外，全部已在真实 Actions 上跑过。** 实测记录见 `进度日志/2026-12-30.md`。

| 项 | 状态 |
|---|---|
| `ci-l1.yml` 在托管 runner 上 green | ✅ **已验证**：首跑 35 s，Python 37/37 + GDScript 三套件 + L1 判定 12/12 PASS，digest 与本地一致 |
| `ci-perf.yml` 在自建 Windows runner 端到端 | ✅ **已验证**：run `52691879648` 全绿（L1 34/34、L2 9/9、L3 3/3、D6 ADJUST），冷机 `ratio 1.000` |
| GitHub 表达式 `fromJSON(vars.PERF_RUNNER_LABELS ...)` | ✅ 已验证（未设仓库变量时走默认 `[self-hosted,windows,x64,perf]`，标签大小写不敏感，能匹配到 `Windows,X64`） |
| `Gate L3` 的 spike2/spike3 多数判定 | ✅ 已验证（COLD 下 3/3 PASS） |
| Windows 峰值内存（10 Hz 采样）vs Linux `time -v` | 仍在用采样口径；本次实测 67.2 MB，判 512 MB 量级足够 |
| Linux 分支的 `run_spikes_release.ps1`（模板路径 / `spike_runner.x86_64` / `/usr/bin/time -v` / `chmod +x`） | **仍未验证**（判定机是 Windows）。换 Linux runner 时首跑即为验证 |

### 9.1 runner 机器前置条件（本次用血的代价换来的，别省）

| 依赖 | 要求 | 本次踩的坑 |
|---|---|---|
| PowerShell 7（`pwsh`） | **真正的 exe 在 PATH 上** | 机器只有系统 5.1；Windows 商店版 pwsh 的**应用别名**对非交互进程 `stat` 报 `EACCES`，Node 系的 Action 会直接崩 → 只认便携版 |
| Python 3.10+ | 在 PATH 上 | 机器上的 `python` 只是别的运行时；`actions/setup-python` 在本机因 `ExecutionPolicy` 拦 `setup.ps1` 而失败（该 Action 无法传 `-ExecutionPolicy`）→ **本仓库故意不用该 Action**，改由 `check_env.ps1` 校验 |
| 电源方案 | 高性能 / 卓越性能 | 平衡方案实测让基线慢 **20%**（71.48 → 59.5 ns/iter） |
| Godot 4.7.2 + release 导出模板 | 见 §7.2 | — |

### 9.2 runner 进程的持久化（未闭合）

本次是用 WMI `Win32_Process.Create` 拉起的**分离进程**（避免被调用方收掉），因此：
- ✅ 不随本轮命令结束而死；
- ❌ **开机不会自启**。`schtasks /create /sc onlogon` 被拒（`Access is denied`，需要管理员）；`svc.cmd install` 同样需要管理员。
- 待办：拿到一次管理员授权后，用 `svc.cmd` 装成服务，或在计划任务里勾"最高权限"。

## 10. 本轮踩的 pwsh / Python 坑（全部已修）

1. **`-f` 格式化的参数里不能做除法**：`"{0}（{1:N1} MB）" -f $name, $len / 1MB` 会**漏掉除法**，把 109,268,480 字节打成 `109,268,480.0 MB`，随后的类型绑定还会报 `Cannot convert to Int32`（错误信息完全指向别处）。必须先算进变量再传。
2. **GitHub 的 pwsh 包装会在脚本末尾 `exit $LASTEXITCODE`**：因此"故意容忍非零退出"的步骤（环境自检、热态探针、三层 gate）**必须显式 `exit 0`**，否则整步变红，且后续 L2/L3/D6 全部被跳过。
3. **Python 判定器在 Windows 控制台（cp936）会 `UnicodeEncodeError`**：`gate.py` 输出含 ✅/⚠️ 的中文 markdown，`print` 直接崩 —— 而且崩在**最后一步**，前面的判定全白算。已修：入口强制 `sys.stdout.reconfigure(encoding="utf-8", errors="replace")`（`gate.py` 与 `measure_d6.py` 都加了）。
4. **相对 `-OutDir` 会让报告静默丢失**（跑批器已修，`heat_probe.ps1` 这次才补）：引擎收到相对路径不按当前目录解析，写进 `%APPDATA%\Godot\app_userdata\<项目名>\`，调用方只看到"探针未产出 JSON"。
5. **`gh auth login --web` 不能挂在短命子进程里**：命令一返回进程被收掉，设备码立即失效（浏览器显示 `not_found`）。必须丢后台长驻进程。
