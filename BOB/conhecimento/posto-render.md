# Render stations (postos de render) — any PC, started from the hub

**Role (user 2026-11-13):** the GPU work of the client pages (Cycles images, the light baked for the web 3D, the 360°
tour, the open-data surroundings) and the Step Inside Unreal/VR. Later, the unattended worker of the Builder app (hub
task 178), once the Hub side gives each station a technical account (doc for Sebastião: «Postos de render e contas
técnicas: o que é preciso», 2026-11-13).

**Any PC (user 2026-11-13):** «quero que seja possível fazer isto em qualquer PC por exemplo se o sebastião quiser
fazer os renders no PC dele, visto que é superior ao meu. Mas quero que antes de começar a usar a gráfica seja
possível nos no HUB darmos a ordem de começar o uso do PC desejado.» So: every station runs the same program with
its own technical account; the hub lists the stations (name, GPU, last signal, free/busy, an «available» switch its
owner controls); each request gets a chosen station and the «Começar neste PC» order — **without that order no PC
uses its GPU**. The first station is the user's home PC (below); Sebastião's PC can be another (asked in the doc).
The setup below is the same on every station.

## Station 1: the user's home PC
2026-11-21: the home station was checked and cleaned with the user (not related to our work) and verified with a Defender
offline scan; usable again.
2026-12-01: the PC went offline in the middle of a final bake (extending-table page); the user turned it on and said
«foi um imprevisto nao vai voltar a acontecer» (an unforeseen event, it will not happen again). The bake then took 63 min
on the RTX 2060 (2 room lightmaps 4096 + furniture + outside, panoramas, 8 previews) and finished.

Inventory 2026-11-07 (script output); GPU confirmed by the user 2026-11-13 («sim é uma RTX 2060»):
Ryzen 9 5900X (12 cores) · 32 GB DDR4-3200 · **RTX 2060 6 GB** (Turing: Cycles uses OptiX) · SATA SSDs, one with
~200 GB free (2026-11-13) · no NVMe yet (2 TB planned before the Unreal phase). Already there (user): Blender
(5.2.2 seen 2026-11-07), Unreal — check the versions.

**Station check 2026-11-18 (Claude on that PC):** `verificar.py` ALL GOOD (Python 3.14.4, Blender 5.2.2 LTS at
`D:\Blender\blender.exe`, git, gh 2.105). Cycles OptiX lists the RTX 2060. NVIDIA driver 610.47. Unreal **5.8** at
`D:\Epic Games\UE_5.8` (the Step Inside target). Free space: D: 165 GB, **C: only 8 GB** (keep Unreal's derived-data
cache and projects on D:). Repo at `D:\AI Super\projects\Discovercasa VR-AR`. ODA File Converter 27.10 (signed
by Open Design Alliance) installed 2026-11-18 at the user's request («instala mas na pasta onde estamos a trabalhar e
usamos o DISCO D») in `<repo>\ferramentas-externas\ODAFileConverter\` (git-ignored). Rule on this PC: tools, Unreal
projects and caches go on D:.
**Blender's temp files go on D: too** (2026-12-15): Cycles writes the tiles of a big bake to `%TEMP%` (several GB for an
8192 light map); with C: at 7 GB free the T3 final failed «Failed OpenEXR write» and baked a NaN light map (K nan, the
log otherwise looked fine). The batch files now `set TEMP=D:\BOB-posto\tmp` and `TMP` before starting the runner
(Blender takes its temp folder from them). After a run, check the log for `ERROR` and `K nan`, not only `FEITO`.
**The station is someone's PC: a run can die under them.** The same evening a game (Counter-Strike 2: 7 GB of RAM, the GPU
at 99 %, 5,6 of 6 GB of video memory) left no room for Blender's 15 GB plus 1 GB more («Malloc returns null … Cycles
Alloc», a C++ exception 171 s into the T3 export). The runner (`_trabalho/posto_envio/correr.py`, local) now tries a failed
command again after 15 min, up to 4 times: failed = exit code ≠ 0, `K nan`, `Failed OpenEXR write` or `Malloc returns
null`; the log says `FALHOU … (tentativa n/4)`, then `FEITO` or `DESISTO`. Big bakes are best left for the night.

**Switched off mid-run (2026-12-16).** The T1 final of `log_web12` died at 00:27 with exit code 1073807364
(0x40010004: the process was ended by Windows — the PC was switched off at night), and the runner went with it, so no
retry. Check with `tailscale status` (`offline, last seen …`) before reading the log. Relaunched the next evening
(`comandos_web6.json`, `lote_t1.cmd` → `log_web13.txt`). **C: was down to 0,2 GB free**: ~4,5 GB of it were
`blender_a*` folders in `C:\Users\PC\AppData\Local\Temp` left by the exports of 11–15/12 (before TEMP moved to D:);
the user said «Sim, apaga» and the 24 `blender_a*` folders (4,5 GB, none of a running Blender) were deleted the
same evening: C: free 10,0 → 14,4 GB (it had already climbed from 0,2 GB by itself). Keep TEMP on D: for every run.
The relaunched T1 (`log_web13`, started 23:45) died the same way: the PC went offline at about 00:20 again. **The PC is
switched off around midnight**: start a long export in the late afternoon (it took ~1,5 h at 1024 samples for the T3 on
the RTX 2060) or ask the user to leave the PC on for the night.

**Graphics card gone (2026-12-17).** The night shutdowns (14/12 00:38, 15/12 01:36, 16/12 00:27, 17/12 00:16) were made
from the Start menu by the PC's user (System event 1074), not power cuts. On 16/12 there were two sudden power losses
(Kernel-Power 41 with bugcheck 0, i.e. no blue screen: ~12:33 and ~16:41) and a GPU fault (`nvlddmkm` event 153,
16:53); the card was last seen at the 16:57 boot. Since the 17/12 14:01 boot Windows does not see the card at all:
all five of its functions (GPU, HDMI audio, USB 3.1, USB-C, HD audio controller) are `CM_PROB_PHANTOM` (not on the PCI
bus), so it is hardware (seating, the PCIe power cable, the power supply or the card), not the driver. The Ryzen 9
5900X has no integrated graphics: without the card the monitor shows nothing while the PC runs. Blender fell back to the
CPU without an error (the log still says `GPU OPTIX`): the T1 final (`log_web14`) baked on 24 threads. Check
`Get-PnpDevice -Class Display` before a long job. Fix: with the PC off and unplugged, reseat the card and both ends of
its power cable; if it is still missing, try another PCIe cable, then test the power supply or the card.
The CPU bake was faster than feared: the T1 light map (8192 px, 1024 samples) was baked in about 2 h 40 min on the
Ryzen (whole run 9734 s, atlas included), but Blender then crashed (`EXCEPTION_ACCESS_VIOLATION`, exit 3221225477) in the
OIDN step (`_sem_ruido`: a compositor render), after warnings that no proper OpenGL context could be made («missing
WGL_ARB_extensions_string»): **without a graphics card `exportar_web.py` cannot finish**, and the baked light, only in
memory, was lost. The runner's retry (same crash after another ~2,7 h) was stopped. Before relaunching on a machine
without a card: save the raw bake to a file right after baking so the finishing steps can be rerun from it (on another
PC if need be), and test the OIDN step there first. The office GTX 1050 Ti is no substitute for this job: about 6×
slower than the RTX 2060 (≈ 6–7 h for this bake) and its 4 GB are half taken by the desktop apps (the T1 bake used
~3,5 GB on the 2060). The user will check the home card in person (2026-12-17).
The card was seen again after the 19:33 boot the same evening and the T1 final was relaunched on it at 19:51
(`lote_t1c.cmd` → `log_web15.txt`). Since then `exportar_web.py` saves the raw bake right after baking, as
`<nome>_lm_cru.npy` (RGB float16, ~400 MB for 8192 px) in TEMP (`D:\BOB-posto\tmp` on the station); there is no
resume option yet: write one (load it, skip the bake, same `lm` UVs) the first time a run dies after its bake.

**Disk budget.** Client pages: tools ~2 GB; per house the drawings, the open data (OSM ~25 MB, terrain ~10 MB), the
Blender scene and the renders/panoramas/page ~1–2 GB → 200 GB is plenty. Unreal 5: engine ~60 GB, each project
10–50 GB plus tens of GB of derived-data cache → a first Unreal test fits; the NVMe when projects grow.

## Privacy
Client drawings, the open-data extracts (they locate a house) and the pages stay under `BOB/_trabalho/` (git-ignored)
and in the hub's private storage — never in Git. BitLocker on that disk, a password on the Windows account. The user
wants this work on that PC (2026-11-13), which implies it may hold client files — confirm once.

## Setting up a station (any PC)
**The user (once):**
1. Install the Claude desktop app and sign in with the same account.
2. Git for Windows and the GitHub CLI if missing; `gh auth login` with the account that pushes Discovercasa/design.
3. Clone on the disk with space, e.g. `git clone https://github.com/Discovercasa/design.git D:\DiscoverCasa\design`.
4. Open that folder in the Code tab and write: «Configura este PC como posto de render: segue
   BOB/conhecimento/posto-render.md». (Another station: the same, with that PC's owner.)

**The Claude session on that PC** (each download or install: name, source, size, and the user's yes first):
1. `git config core.quotepath false`; `python BOB/ferramentas/verificar.py` (Python ≥ 3.10, Blender, git, scratch).
2. Blender in the same family as the office (5.2.x); `BLENDER_EXE` if not found. GPU check:
   `blender -b --factory-startup --python-expr "import bpy; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.refresh_devices(); print([d.name for d in p.devices])"`
   must list the RTX 2060. `ferramentas/pagina/casa_blender.py` picks OptiX on RTX cards by itself (prints
   `GPU: OPTIX …`), CUDA otherwise (the office GTX 1050 Ti: OptiX lists it but its kernel fails).
3. A recent NVIDIA Studio driver (ask before installing).
4. ODA File Converter (free, DWG → DXF; ask before downloading).
5. Python packages: none for the BOB tools (standard library); numpy only inside Blender.
6. Unreal: note the installed version (Step Inside targets 5.8).
7. Report what was missing and what was installed; record it in `conhecimento/registo-conversas-2026-3.md` and here.

## Working on it
- **Phase 1 (now):** the heavy jobs run in a Claude session on that PC (repo + tools there). Client files come from
  the hub's private storage by the one-time-key route, or the user copies them.
- **Driven from the office session (user 2026-11-18, set up the same day):** «eu quero poder trabalhar nesta sessão e
  fazer tudo nesta sessão mas os renders funcionarem no PC de casa» — the Claude session on the company account (office
  PC) does all the thinking; the home PC only executes, its own Claude app is not used. Link: Tailscale on both PCs
  (same tailnet) + Windows OpenSSH Server on the home PC, key-only (password login off), firewall open only to the
  Tailscale range 100.64.0.0/10. The office PC reaches it as `ssh posto-casa` (alias in `~/.ssh/config` there; key
  `id_ed25519_postocasa`). Working folder on the home PC: `D:\BOB-posto\`. Test 2026-11-18: Blender 5.2.2 over SSH
  renders with OptiX on the RTX 2060 (960×540, 128 samples, 2.6 s). GUI jobs (Unreal editor) must run in the user's
  logged-in desktop (a scheduled task started over SSH), not in the SSH session. To cut access: Tailscale off on the
  home PC, or delete the `bob-escritorio` line in `C:\ProgramData\ssh\administrators_authorized_keys`.
- **Unreal phase postponed (user 2026-11-18):** asked «Começamos o Unreal do Step Inside a partir daqui?», answer «Mais tarde»; when resumed it is driven from the office session.
- **Unreal phase resumed (user 2026-11-24, «sim avança»):** driven from the office session over SSH. Unreal 5.8.4 at
  `D:\Epic Games\UE_5.8`; project `D:\BOB-posto\unreal\StepInside` (content only); Unreal caches on D:
  (`D:\BOB-posto\unreal\DDC`, Zen data path in the project's DefaultEngine.ini) because C: has ~14 GB free. Windowed jobs
  (editor, -game) run in the logged-in desktop through a one-off scheduled task (`schtasks /RU pc /IT`), deleted after
  use. In -game runs the log and the CSV go to `%LOCALAPPDATA%\UnrealEngine\5.8\Saved\`. First GPU test: 87–91 FPS at
  1080p with Lumen (`step-inside/docs/fase4/README.md`).
- **VR (2026-11-24):** a second Unreal project `D:\BOB-posto\unreal\StepInsideVR` (forward, baked light, OpenXR) with its
  scripts in `D:\BOB-posto\step-inside\unreal-vr\`. The user asked that the VR tour start on request once the headset is
  connected: procedure in `step-inside/docs/fase8/README.md` («Iniciar o tour VR»). No headset software installed yet.
- **Client-page renders (user 2026-11-18):** first «usa o PC do escritório onde esta sessão corre», then the same day
  «podes correr os renders no PC de casa na RTX2060» → full pages render on this station, driven over SSH from the
  office session (tools from `git pull`, the house's casa*.json copied by scp into `D:\BOB-posto\<obra>\`, results
  copied back; the client data stays local, never in Git). The office GTX 1050 Ti is for quick previews. (Senhora da Hora 360° finals on this station: see «Long batches outside the SSH session», 2026-12-10, below.)
- **Matosinhos renders on the office PC (user 2026-11-20):** «faças os renders deste novo projeto no pc da empresa»
  (correcting a first reading that took them for Ribamar's; Ribamar's stay on hold). Office card GTX 1050 Ti, CUDA.
  Measured there: an 800×500 preview at 32 samples ≈ 40–55 s per view; a 2048×1024 panorama at 32 samples ≈ 4 min.
  Finals: images 1800×1125 at 96 samples, panoramas 3072×1536 at 64 (chosen by Claude to fit one night on that card).
- **Office card video memory (2026-11-24):** the GTX 1050 Ti has 4 GB and the furnished, planted Matosinhos model fills
  it; the desktop apps and every open WebGL tab (the page previews in Claude's browser pane) take their share. With the
  previews open an interior image (2400×1500, 128 samples) took 4 h and panoramas up to 2,7 h; with the previews closed
  the next interiors took 8–22 min. Close the 3D previews (and check `nvidia-smi`) before starting a batch there.
- **CC0 assets (user 2026-11-18: «Sim, podes»):** photo textures and models from Poly Haven (public domain), fetched by
  `ferramentas/pagina/descarregar_ativos.py` (manifest with source, licence, size) into `_trabalho/assets/polyhaven`
  (office) and copied to `D:\BOB-posto\assets` (station); renders run with `--ativos D:\BOB-posto\assets`. Never in Git.
- **Shutting it down when done (user 2026-11-19):** «consegues encerrar o meu PC de casa quando tiver feito?» → copy the
  results to the office and check them (MD5) first, then `shutdown /s /t 60 /c "<message>"` over SSH (`shutdown /a`
  cancels). No Wake-on-LAN: the user switches it on for the next job.
- **Long batches outside the SSH session (2026-12-10, Senhora da Hora 360° finals):** jobs started over SSH die or hang when
  the connection drops (stdout pipe). Run long batches as a one-off scheduled task (`schtasks /RU pc /IT`, deleted right after)
  that runs a .cmd chaining the batches (`_trabalho/posto_envio/lote.cmd`); the runner logs only to its log file. First 360°
  finals there (user 2026-12-10: «Sim, começa já mas usa o PC de casa não este»): ~2,5–5 min per 4096×2048 photo at 128
  samples (the office 1050 Ti is about 6× slower).
- **No window on the desktop (2026-12-15):** the task runs in the desktop of whoever is using the PC; its console window
  was closed during a T3 export (python and Blender gone together, no crash, no log line). The .cmd now starts the runner
  with `pythonw.exe` through `start ""` and the runner starts Blender with `CREATE_NO_WINDOW`: nothing to close by mistake.
- **Following from elsewhere (optional, ask first):** Remote Control in the Claude app (phone, office); later SSH
  (OpenSSH + a VPN such as Tailscale) so an office session can start jobs there.
- **Memory:** a session there does not see the office conversations; the shared memory is the repo (`BOB/CLAUDE.md`,
  `conhecimento/`) — keep it current.
- **Phase 2 (hub task 178):** the worker — the same small Python program on every station. Idle by default: it sends
  a heartbeat and only takes a request whose station is itself AND whose «Começar neste PC» order was given in the
  hub; then it downloads the drawings, runs the reader and Blender, uploads the page «por aprovar», writes the Log
  (which station) and deletes the downloaded drawings. It signs in with its station's technical account; the secret
  lives only in that PC's Windows Credential Manager. Waits for Sebastião (accounts, unattended sign-in).
