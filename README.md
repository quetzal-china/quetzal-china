<p align="left">
  <img src="./assets/header.svg" width="820" alt="liuyuxin · Quetzal — building useful software, one detail at a time." />
</p>

I’m a second-year **Software Engineering** student at **Northwestern Polytechnical University**. I build tools for AI agents and control software for robots. In both settings, I’m interested in how a system decides what to do next and how to trace a failure back to the decision that caused it.

<p align="left">
  <samp>
    <a href="https://github.com/quetzal-china?tab=repositories">projects</a> ·
    <a href="https://github.com/search?q=author%3Aquetzal-china+is%3Apr+-user%3Aquetzal-china&amp;type=pullrequests">pull requests</a> ·
    <a href="mailto:liuyuxin070805@163.com">email</a>
  </samp>
</p>

### Open Source Contributions

<!-- CONTRIBUTIONS:START -->
<p align="left">
  <img src="./assets/contributions-summary.svg" width="820" alt="12 merged pull requests across 6 selected public projects. Code and documentation." />
</p>

<p align="left">
  <a href="https://github.com/github/spec-kit/pulls?q=is%3Apr+is%3Amerged+author%3Aquetzal-china">
    <img src="./assets/contrib-spec-kit.svg" width="820" alt="github/spec-kit: 1 merged PR. Fixed self-upgrade detection for uvx environments stored in relocated caches." />
  </a>
</p>

<p align="left">
  <a href="https://github.com/QwenLM/qwen-code/pulls?q=is%3Apr+is%3Amerged+author%3Aquetzal-china">
    <img src="./assets/contrib-qwen-code.svg" width="820" alt="QwenLM/qwen-code: 1 merged PR. Documented the standalone MCP probe timeout and corrected troubleshooting guidance." />
  </a>
</p>

<p align="left">
  <a href="https://github.com/libuv/libuv/pulls?q=is%3Apr+is%3Amerged+author%3Aquetzal-china">
    <img src="./assets/contrib-libuv.svg" width="820" alt="libuv/libuv: 2 merged PRs. Clarified Unix memory queries and restored the uv_sleep example in the API docs." />
  </a>
</p>

<p align="left">
  <a href="https://github.com/Minireel/HGhub/pulls?q=is%3Apr+is%3Amerged+author%3Aquetzal-china">
    <img src="./assets/contrib-hghub.svg" width="820" alt="Minireel/HGhub: 5 merged PRs. Improved playback resume, modifier-key handling, and update rate-limit messages." />
  </a>
</p>

<p align="left">
  <a href="https://github.com/Unidata/cftime/pulls?q=is%3Apr+is%3Amerged+author%3Aquetzal-china">
    <img src="./assets/contrib-cftime.svg" width="820" alt="Unidata/cftime: 1 merged PR. Preserved fractional microseconds when parsing reference dates." />
  </a>
</p>

<p align="left">
  <a href="https://github.com/jinzhongjia/zig-analyzer/pulls?q=is%3Apr+is%3Amerged+author%3Aquetzal-china">
    <img src="./assets/contrib-zig-analyzer.svg" width="820" alt="jinzhongjia/zig-analyzer: 2 merged PRs. Fixed completion before numeric literals and signature selection in chained calls." />
  </a>
</p>

<details>
<summary><samp>Representative pull requests →</samp></summary>

| Project | Merged pull requests |
| :--- | :--- |
| github/spec-kit | [#5801](https://github.com/github/spec-kit/pull/5801) |
| QwenLM/qwen-code | [#19864](https://github.com/QwenLM/qwen-code/pull/19864) |
| libuv/libuv | [#5507](https://github.com/libuv/libuv/pull/5507) · [#5506](https://github.com/libuv/libuv/pull/5506) |
| Minireel/HGhub | [#141](https://github.com/Minireel/HGhub/pull/141) · [#137](https://github.com/Minireel/HGhub/pull/137) · [#139](https://github.com/Minireel/HGhub/pull/139) |
| Unidata/cftime | [#449](https://github.com/Unidata/cftime/pull/449) |
| jinzhongjia/zig-analyzer | [#586](https://github.com/jinzhongjia/zig-analyzer/pull/586) · [#584](https://github.com/jinzhongjia/zig-analyzer/pull/584) |

</details>

<sub>Counts cover these 6 selected public projects only. Snapshot: 2026-12-13 07:11 UTC.</sub>
<!-- CONTRIBUTIONS:END -->

I contribute to developer tools, runtimes and Python libraries. I also take part in open-source initiatives at NWPU’s School of Software. Some of my favorite fixes involve small details that change what a user sees, from a timestamp losing precision to an editor suggesting the wrong function signature.

<details>
<summary><samp>More pull requests →</samp></summary>

These are live filtered lists. Open pull requests may include drafts; their latest status is shown on GitHub.

| Project | Work proposed |
| :--- | :--- |
| [Spec Kit](https://github.com/github/spec-kit/pulls?q=is%3Apr+is%3Aopen+author%3Aquetzal-china) | Bundle validation, extension catalogs, and CLI checks |
| [Qwen Code](https://github.com/QwenLM/qwen-code/pulls?q=is%3Apr+is%3Aopen+author%3Aquetzal-china) | Extension source parsing and ignore-file handling |
| [mcptools](https://github.com/f/mcptools/pulls?q=is%3Apr+is%3Aopen+author%3Aquetzal-china) | Forward prompt arguments through tool entry points |
| [thriftpy2](https://github.com/Thriftpy/thriftpy2/pulls?q=is%3Apr+is%3Aopen+author%3Aquetzal-china) | RPC timeouts, binary lengths, and JSON decoding |

[All open pull requests →](https://github.com/search?q=is%3Apr+is%3Aopen+author%3Aquetzal-china+-user%3Aquetzal-china&type=pullrequests)

</details>

### Selected Work

#### Agent infrastructure & applications

I build persistent workspaces where local and cloud agents can share tools and reuse workflows across sessions. For **EvidenceWalk**, I worked on the application architecture and the way the system organizes evidence. I also built **[cgscope-mcp](https://github.com/quetzal-china/cgscope-mcp)** to find out which cgroup imposed a Linux worker’s CPU or memory limit. Both the CLI and the MCP tool point to the files that set the limit.

#### Software testing & research

In **Agentic Testing Workbench**, I use coverage reports to show a coding agent which paths its tests missed. Mutation testing reveals which deliberately introduced faults the tests fail to catch. The agent uses both signals to refine its tests before the next regression run. **Model Discovery Lab** explores a related problem in research automation — whether a strategy that works on one task carries over to unfamiliar ones.

#### Robotics & distributed control

For a **distributed multi-robot system**, I worked on control algorithms, communication protocols and the supervisory software used to coordinate vehicles. I followed the system from simulation through integration and testing on physical robots. On an **autonomous basketball robot**, I implemented behavior as a state machine, integrated it with ROS and tested navigation on the physical robot.

#### AI performance & quantitative research

My work on custom operators for **Ascend CANN** earned a campus developer award. Through **Ubiquant** challenges, I’ve worked on GPU inference performance for large language models and on quantitative research problems. I also build my own tools for developing operators and running repeatable quantitative experiments.

### Toolbox

| | Technologies I work with |
| :--- | :--- |
| **Languages** | Python · C/C++ · Java · TypeScript |
| **Applications** | Vue · Spring Boot · FastAPI |
| **Systems** | Linux · Docker · Git · ROS |
| **Testing** | pytest · JUnit · JaCoCo · PIT |

---

I’m open to **research internships** and **engineering collaborations**, especially in agent evaluation, software reliability and robotics.
<br />[liuyuxin070805@163.com](mailto:liuyuxin070805@163.com)
