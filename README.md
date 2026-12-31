# Rationality

Work on the foundations of good reason: how to reason well without a final authority, starting from a minimal point and adding only what is explicitly declared.

## Read in this order

| Document | What it answers |
|---|---|
| [DECLARATION.md](DECLARATION.md) | What are we making? The goal and the current design, on one screen. |
| [SPEC.md](SPEC.md) | Where does it stand? What is agreed, what is not, what is open, how we got here, and where everything is kept. |
| [Thesis of Fundamental Reason.md](<Thesis of Fundamental Reason.md>) | What does it all answer to? The framework that builds good reason from a minimal starting point. |
| [language/README.md](language/README.md) | How do I write reasoning in the common language, merge two people's chains, and see where they part? |
| [sampling/README.md](sampling/README.md) | How do I put a question to several AI agents and get a verdict that leads back to the exact words of its sources? |
| [visual/README.md](visual/README.md) | How do I walk through a chain on a page, watch its answer build up, and see where two chains part? |
| [engine/README.md](engine/README.md) | How do I run the engine built in December 2026, and how do I read its answers? Its jobs, theories and decisions are in [engine/DESIGN.md](engine/DESIGN.md). |

The declaration, the spec and the engine design are generated from [spec/project.json](spec/project.json). To change them, edit that file and run `python3 tools/spec/build.py`.

## The other folders

| Folder | What it holds |
|---|---|
| [examples/](examples/) | Worked arguments the engine can load. The language keeps its own in `language/examples/`. |
| [tests/](tests/) | The tests of the language, of the sourced chains, of the page and of the engine, how often its [readings](tests/readings/README.md) are right, whether its answer follows a [nuance](tests/nuances/README.md), and the [sample chain](tests/samples/README.md). |
| [legacy/](legacy/README.md) | Replaced work, kept for reference only. |
