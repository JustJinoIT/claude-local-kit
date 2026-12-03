# claude-local-kit

[한국어](README.md)

Run Claude Code against a **local Ollama model on a 16GB Apple Silicon Mac**, and keep using your Claude Code memory.

- `claude-local` launches Claude Code on a local model (default `qwen3.5:9b`, 64k context). It does not change your normal Claude Code settings.
- **Memory recall hook.** It does not load your whole memory index (`~/.claude/projects/<dir>/memory/`) into the prompt. On each prompt it attaches only the relevant lines.
- `cl` helps when a Claude session stops, for example at a usage limit. It builds a handoff note from the last Claude conversation in the current folder, then continues in local mode.

This is a personal project, not an official Anthropic tool.

Everything runs on your machine (Ollama on `127.0.0.1`). Nothing is sent anywhere else.

## Why

Loading the full memory index made every local request about 11.4k tokens before the user's question. A 9B model on a 16GB Mac takes tens of seconds just to read that, and the index rarely contains the actual answer.

The hook picks relevant memory lines with a local embedding model (bge-m3) plus keyword search, and attaches only those.

## Results (summary)

All criteria were written down before measuring. Every later change and its reason is logged in [bench/PREREGISTRATION.md](bench/PREREGISTRATION.md), including results that were unfavorable or not significant.

- Setup: MacBook (Apple M5, 16GB), Ollama, `qwen3.5:9b` Q4_K_M, 64k context.
- OLD is the previous setup, which loads the full memory index. NEW is this kit.
- Questions were written by a separate agent that never saw the retrieval code. Question sets used for tuning were retired, and final numbers come from a never-seen set, scored once.

| | OLD | NEW | note |
|---|---|---|---|
| First-request input tokens (median, 50 pairs) | 11,450 | 8,030 | |
| Wall time per question (median, 50 pairs, ABBA order) | 90.4s | 56.4s | NEW faster in 42/50, Wilcoxon p<0.001 |
| Cold prompt read (6 interleaved pairs) | 38.2s | 27.8s | NEW faster in all 6 |
| Memory questions answered correctly (blind, 45) | 20 | 37 | only OLD right: 4, only NEW right: 21, McNemar p<0.001 |
| Fabricated answers (45) | 11 | 3 | |
| Answer present in attached memory (45 held-out) | — | 36/45 | earlier keyword hook: 17/45 |

Two judges (Sonnet and Opus) graded independently without knowing which answer came from which setup. They agreed on 89 of 90 verdicts; for the one disagreement the stricter verdict (Opus) is used.

The first 20 questions pointed the same way (11→17) but were not significant (p=0.15). So a follow-up was preregistered and 25 unused questions were measured (9→20, p=0.003). The 50 timing pairs are those 45 questions plus 5 unrelated questions.

On 40 randomly chosen real prompts, the attached memory was also checked against the memory files:

- helpful 8, neutral 23, potentially misleading 9
- Most misleading cases came from memory files that keep an outdated fact next to its update.
- Each attached block therefore shows its file's last-modified date, and the kit's rules tell the model that memory can be outdated and to check that files and commands exist before recommending them.
- Keeping memory files tidy (edit the old line instead of appending) helps most.

## Compared with claude-code-local

On the same Mac I also ran [claude-code-local](https://github.com/nicedreamzapp/claude-code-local) (commit 1a5482a, MLX server) on the same 45 questions. For each question the six answers were shuffled and graded blind by two models (264 of 270 labels agree; Opus labels below).

| Setup | Correct (45) | Fabricated | Time (median) |
|---|---|---|---|
| claude-code-local 16GB tier as shipped (Qwen3.5-4B bf16, 16K, `--bare`) | 7 | 2 | 55s |
| Same server + full memory index | 7 | 5 | 119s |
| Same server + this kit's recall hook | 32 | 3 | 50s |
| Same server + Qwen3.5-9B 4bit, 64K + hook | 28 | 3 | 28s* |
| **This kit (Ollama qwen3.5:9b + hook)** | **38** | 1 | 56s* |

\* Measured in a separate block or on another day, so time is for reference only.

- claude-code-local's 16GB tier runs `--bare`, which turns memory off by design. The 7 means that setup, as shipped, rarely answers questions about your past work.
- On the same server and model, adding the recall hook took correct answers from 7 to 32 (McNemar p<0.0001).
- This kit's default (Ollama 9B) had the most correct answers (38 vs 28 for the same server with 9B, p=0.02). claude-code-local's server rewrites the system prompt and tool descriptions, and the Ollama answers are from another day, so don't read this as "MLX is worse than Ollama".
- Coding tasks, 10 runs each (tests must pass): claude-code-local 16GB tier 0 (9 of 10 runs stopped at the 16K context limit), same server + 9B 64K + hook 3. For reference, this kit got 8 on another day.
- Peak server memory: 4B bf16 9.7GB, 9B 4bit 6.9GB.

I also re-ran the same 45 questions through the shipped `claude-local` itself (H6c, H6d), graded blind alongside the measured setups' answers:

- Default mode (Ollama): 36/45. The measured setup got 39/45 in the same grading.
- `CLAUDE_LOCAL_BACKEND=mlx` (claude-code-local server, 4B, 16K): 36/45. The measured setup (32 in the table) got 32/45 in the same grading.

Details and scripts are in `bench/` (H6 to H6d).

## Install

Requirements: macOS, [Ollama](https://ollama.com), Claude Code, python3 (no extra packages)

```sh
git clone <this repo> && cd claude-local-kit
./install.sh              # default model qwen3.5:9b; or ./install.sh <ollama model>
```

What it installs:

- `~/.claude-local-kit/`: hook, settings and rules. Existing files are backed up, and a `rules.md` you edited is kept.
- `~/.local/bin/claude-local` and `~/.local/bin/cl`
- Ollama models `<model>-64k` and `bge-m3` (about 0.7GB)

Recommended: by default, Ollama unloads a model after 5 minutes idle (`ollama serve --help`) and stalls while reloading it. Raise the keep-alive time:

```sh
launchctl setenv OLLAMA_KEEP_ALIVE 4h   # then restart the Ollama app
```

Uninstall: `./uninstall.sh` moves everything to the Trash. Ollama models are kept; remove them with `ollama rm` if you want.

## Use

```sh
claude-local          # local mode in the current folder
cl                    # continue an interrupted Claude session here, in local mode
cl --dry-run          # only write the handoff note and print its path
```

The recall hook needs no setup. It finds the memory folder for the current project automatically.

- The first time, it embeds the memory lines in the background, and that turn uses keyword search only.
- After that, recall takes about 0.7s per prompt.

In local mode, your normal Claude Code user and project settings (plugins, hooks, permissions) are not loaded; only this kit's settings are. On a small model they alone added thousands of tokens to the first request (measured: 8.2k → 3.5k tokens). Reading `.env`, `.pem` and `.key` files is denied.

### Using the claude-code-local server

If you already run the MLX server from [claude-code-local](https://github.com/nicedreamzapp/claude-code-local), keep it running and start:

```sh
CLAUDE_LOCAL_BACKEND=mlx claude-local
```

- The server address defaults to `127.0.0.1:4000`; change it with `CLAUDE_LOCAL_URL`.
- The context limit is read from the server's `/health` (16K on its 16GB tier).
- That server takes Claude model names (`claude-sonnet-4-6`), so you don't need to change the model name.

## Tests and reproduction

```sh
python3 -m pytest -q tests
cd bench && ./run_sample.sh     # retrieval accuracy on a public, fictional memory set
```

`bench/` contains the measurement scripts, pinned configs with hashes, and aggregated results. The original questions were built from personal memory, so they are not published. The fictional sample set lets anyone run the same procedure.

## License

MIT
