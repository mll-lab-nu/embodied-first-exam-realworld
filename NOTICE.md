# Notice

This repository is released under the [MIT License](LICENSE), Copyright (c) 2026 Kangrui Wang and Embodied First
Exam contributors. Some of its files come from, or show, third-party work. Each task lists the sources of its own
files in `files/README.md`; this page collects them.

| Source | Licence | What this repository holds | Where |
|---|---|---|---|
| [RoboDojo](https://github.com/RoboDojo-Benchmark/RoboDojo) assets (Hugging Face `RoboDojo-Benchmark/RoboDojo`) | Apache License 2.0 ([copy](LICENSES/Apache-2.0.txt)) | models of the cup, the chessmen, the numerals, the mat and the ARX X5 wrist-camera mount, converted to STL and scaled to mm with no other changes; the bowl, reduced to its cross-section and revolved | `tasks/robodojo/*/files/stl/`: the files named `*_robodojo_*` and `x5_wrist_camera_base_mm.stl` |
| [RoboARC](https://github.com/mll-lab-nu/RoboARC) @ `153eb8c`, Copyright (c) 2026 The RoboARC authors | MIT License | puzzle parts exported from its models (STL, in mm), start positions taken from its scenes, renders of its scenes | `tasks/roboarc/*/files/` |
| I2RT YAM arm model ([i2rt](https://github.com/i2rt-robotics/i2rt); MuJoCo Menagerie `i2rt_yam`), copyright 2025 i2rt robotics | MIT License | the arm as it appears in simulation renders | `tasks/roboarc/*/files/images/`, `tasks/pandadyn/*/files/images/`, `tasks/robopaint/*/files/images/` |
| Franka Panda model shipped with [ManiSkill 3](https://github.com/haosulab/ManiSkill) | Apache License 2.0 ([copy](LICENSES/Apache-2.0.txt)) | the arm as it appears in simulation renders | `tasks/pandadyn/pandadyn-d04-*`, `tasks/pandadyn/pandadyn-s10-*` (`files/images/`) |
| IKEA 365+ stand parts, reconstructed from IKEA's assembly instructions (Hugging Face `MLL-Lab/embodied-first-exam-public`, `ikea-mujoco/`) | CC BY 4.0 | the parts as they appear in a simulation render (no meshes) | `tasks/roboarc/roboarc-ikea365-real/files/images/` |
| Taidō Sōtō, *Ensō* (19th century), Minneapolis Institute of Art 2001.267.2 | public domain | the target picture, thresholded and divided into regions | `tasks/robopaint/robopaint-enso-taido-real/` (see `files/NOTICE-exemplar.md`) |
| [Make Me a Hanzi](https://github.com/skishore/makemeahanzi) @ `bddc96d`, derived from the fonts AR PL KaitiM GB and AR PL UKai (Arphic Technology) | Arphic Public License ([text](tasks/robopaint/robopaint-kaishu-yong-real/environment/ARPHICPL.TXT)) | the outlines of 永 and their rendering as the target picture | `tasks/robopaint/robopaint-kaishu-yong-real/` (see `environment/NOTICE-exemplar.md`) |
| Wang Xizhi, Preface to the Orchid Pavilion Poems (蘭亭序), the Shenlong hand copy attributed to 馮承素 (Tang dynasty), Palace Museum, Beijing (Wikimedia Commons `File:神龍蘭亭序全.JPG`) | public domain (PD-Art, PD-old-100-1923) | the characters 山, 風, 和 and 年 as target pictures, thresholded and divided into regions | `tasks/robopaint/robopaint-xingshu-*-real/` (see `files/NOTICE-exemplar.md`) |
| Zhang Xu, Four Ancient Poems (古詩四帖, Tang dynasty), Liaoning Provincial Museum (Wikimedia Commons `File:張旭 古詩四帖.jpg`) | public domain (PD-old-70) | the characters 文 and 真 as target pictures, thresholded and divided into regions | `tasks/robopaint/robopaint-caoshu-*-real/` (see `files/NOTICE-exemplar.md`) |
| mypaint-brushes 2.0.2 | CC0 1.0 | brush settings frozen into the RoboPaint judges' instance files | `tasks/robopaint/*/files/judges/` |

Everything else (the robot service, the agent-side client, the scripts, the protocol documents, and every file a
task's `files/README.md` marks "made for this task") is under this repository's MIT License.
