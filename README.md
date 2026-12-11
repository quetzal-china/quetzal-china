# Yuxin Liu · Quetzal

I'm a software engineering undergraduate at Northwestern Polytechnical University (NWPU), China. I work on coding agents, accelerator operators, and robot control software. I'm open to internships in AI infrastructure and systems engineering. [Email me](mailto:liuyuxin070805@163.com)

## What I'm building

[**cgscope-mcp**](https://github.com/quetzal-china/cgscope-mcp) answers a question I ran into on Linux: *which cgroup actually limits this worker?* Give it a PID and it walks the visible cgroup v2 hierarchy, showing the CPU and memory limits alongside the kernel files that set them. You can run it from a terminal or call it from an MCP client.

In one test, libuv reported 8 available CPUs. The parent slice did have an 8-CPU quota, but the worker's own group only had 2 CPUs of bandwidth. Swapping the quotas moved the limiting file to the parent. [Kernel readings from both runs](https://github.com/quetzal-china/cgscope-mcp/blob/8ca24ef01967e733ecc9ea16604bf9dedd5bb2df/docs/reproduce.md#when-a-runtime-reports-eight-cpus-for-a-two-cpu-quota) · [Try the release](https://github.com/quetzal-china/cgscope-mcp/releases/tag/v0.1.0)

## Selected upstream contributions

| Project | Merged change |
| --- | --- |
| cftime | Preserved a microsecond that could disappear when parsing the fractional seconds in a reference date. [PR #449](https://github.com/Unidata/cftime/pull/449) |
| zig-analyzer | Fixed completion immediately before a number literal and signature help inside chained calls. [PR #586](https://github.com/jinzhongjia/zig-analyzer/pull/586) · [PR #584](https://github.com/jinzhongjia/zig-analyzer/pull/584) |
| HGhub | Fixed “resume from history” opening the first episode after a playlist was renamed. The player can recover the saved episode and position when the match is unambiguous. [PR #141](https://github.com/Minireel/HGhub/pull/141) |
| libuv | Clarified how Unix process limits affect memory queries and fixed a C example that was missing from the rendered API docs. [PR #5506](https://github.com/libuv/libuv/pull/5506) · [PR #5507](https://github.com/libuv/libuv/pull/5507) |
| Qwen Code | Corrected the MCP guide after reproducing a slow-starting server that connected in the interactive session but timed out in the standalone 10-second status check. [PR #19864](https://github.com/QwenLM/qwen-code/pull/19864) |

I use coding agents for parts of this work. The linked PRs document the fixes, how they were tested, and the assistance used.

## Beyond open source

- **Robotics:** I work on state machines and ROS integration for autonomous basketball robots, and on supervisory control, simulation, and hardware commissioning for a distributed multi-robot system.
- **AI systems:** My Ascend C operator development received a CANN campus developer award. I've also taken part in Ubiquant's LLM performance and quantitative research challenges.
- **Agents and testing:** My work on EvidenceWork covers architecture and technical leadership. In Model Discovery Lab and my testing workbench, I explore how to evaluate an agent's changes with repeatable experiments, coverage, and mutation tests.

<details>
<summary>Tools, earlier contributions, and coursework</summary>

I use Python, C/C++, Java, TypeScript, and Kotlin. My tools include Linux, Docker, CMake, ROS, PyTorch, OpenCV, Ascend C, FastAPI, Spring, Vue, React, the Android SDK, pytest, JUnit, JaCoCo, and PIT.

Earlier PRs cover [retry scheduling in tenacity](https://github.com/jd/tenacity/pull/770), [stream boundaries in tqdm](https://github.com/tqdm/tqdm/pull/1907), [assignment semantics in mypy](https://github.com/python/mypy/pull/22312), [generator edge cases in Faker](https://github.com/joke2k/faker/pull/2506), and [streamed requests in the Databricks SDK](https://github.com/databricks/databricks-sdk-py/pull/1657).

Other public work includes a [Linux disk migration skill](https://github.com/quetzal-china/linux-disk-expand-migration-skill), [InstantMath](https://github.com/quetzal-china/InstantMath), [KnowledgeHub](https://github.com/quetzal-china/KnowledgeHub), [DJIdemo](https://github.com/quetzal-china/DJIdemo), and a [ROS 2 elevator system](https://github.com/quetzal-china/elevator_system_for_ros2).

</details>

## Upstream activity

[![December 1–11, 2026: 11 merged upstream PRs. HGhub 5, zig-analyzer 2, libuv 2, cftime 1, Qwen Code 1.](https://raw.githubusercontent.com/quetzal-china/quetzal-china/main/assets/upstream-contributions.svg)](https://github.com/pulls?q=is%3Apr+is%3Amerged+author%3Aquetzal-china)
