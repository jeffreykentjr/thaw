# itch-kit

Pushes a game to itch.io under the persona its repository names, and refuses when anything says the key, the account, the game or the build belongs to another persona. `itch-release` asks the itch API which account the key belongs to before it uploads, scans the build for strings that must never ship under that persona, and never lets butler fall back to its default login or to `BUTLER_API_KEY`. `butler_guard.py`, installed as `butler`, refuses every bare `butler push`, `login` and `logout`, and any other account command that does not name a registered persona key.

## Contract

```sh
itch-release persona add PERSONA       # prompt for a key (getpass); keep it only if /profile names the persona's user
itch-release persona check [PERSONA]   # re-run /profile on stored keys: username, file mode, still valid
itch-release persona list              # personas and usernames; never keys
itch-release preflight [--config FILE] [--root DIR] [--ci]
itch-release push      [--config FILE] [--root DIR] [--ci]
```

Every command also takes `--itch-dir DIR` (default `~/.config/itch`), `--butler PATH` (default: `butler` in the registry, else `butler` on `PATH`) and `--api-base URL` (default `https://api.itch.io`; plain http only on loopback, for the tests). Exit status: 0 done, 1 refused or failed, 2 bad usage. There is no `--yes`.

### Machine-local files (never tracked)

```
~/.config/itch/                    0700
  personas.toml                    registry: persona -> itch user, key file, forbid list; the real butler
  personas/<persona>.key           0600  one API key, the bare string butler's -i reads
  personas/<persona>.forbid        0600  one string per line that must never ship under this persona
```

```toml
schema = 1
butler = "~/.local/lib/itch-butler/butler"

[persona.pen-name]
itch_user = "penname"
key_file  = "personas/pen-name.key"
forbid    = "personas/pen-name.forbid"
```

There is no `~/.config/itch/butler_creds`. Make keys under itch.io Settings > API keys, one per persona per machine; a `butler login` key carries the `wharf` scope and `/profile` may refuse it. The registry is the only file that links personas: never vendor it, commit it or quote it.

### Per-game config (tracked)

`release/itch-publish.toml` in the game, or the path given to `--config`. Channel globs are relative to `--root`, the current directory by default, so run from the repository root.

```toml
schema  = 1
persona = "pen-name"
target  = "penname/pen-game"                                  # itch USER/GAME
version = { file = "release.json", key = "version" }        # or { from = "git-tag", strip_prefix = "v" }
# domains = ["games.example.com"]                           # only when the game is served from a custom domain

[channels]                                                  # channel = glob of exactly one artifact
html5 = "dist/pen-game-*-html5.zip"
```

### Checks

`preflight` runs checks 1 to 8 and prints what a push would send. `push` runs them, then 9, and stops at the first failure.

| Check | Refuses when |
| --- | --- |
| 1 config | the config does not load, its persona is not in the registry, or the target's user is not that persona's `itch_user` (a target copied from the other persona's repo) |
| 2 env | `BUTLER_API_KEY` is set (local mode); butler prefers it to `-i` without saying so |
| 3 key file | `~/.config/itch/butler_creds` exists (the refusal prints the `mv` that retires it); `~/.config/itch` or its `personas/` is not yours or is open to group or others; the key file is missing, not yours, not mode 0600, not under `personas/`, or resolves to `butler_creds` |
| 4 account | `GET /profile` names another user (compared without case); a 401 or 403 says to run `persona add` with a settings key |
| 5 game | `GET /profile/games` lists no game at the account's own address, taken from the `/profile` `user.url` host (so an underscore in a username matches itch's hyphenated subdomain), or at a custom domain listed in the config's `domains` |
| 6 artifacts | a channel glob matches other than one file, or the version does not resolve or is empty. Each file is then copied into the private work directory with its SHA-256; that copy is what is scanned and pushed, so a rebuild during the prompt changes nothing |
| 7 leak scan | any forbid-list line appears in the build. Every zip member, the archive comment and each member's comment and path are read; gzip, xz and bzip2 members are decompressed and zips nested at any offset are opened, up to 4 levels. Text is matched as UTF-8 and as UTF-16 in both byte orders, casefolded, with each run of whitespace made one space. A brotli or zstd member, a nesting deeper than 4 or an unreadable nested archive is refused, never skipped. The finding names the path inside the zip and the forbid list's line number, never the string |
| 8 probe | `butler -i KEYFILE status USER/GAME` exits non-zero, or the butler it would run is the guard |
| 9 confirm | stdin or stderr is not a terminal, or the owner does not type the game slug at the `/dev/tty` prompt (local push only). The prompt does not show the slug and a piped answer is refused |

Then for each channel `push` checks the staged copy's SHA-256 again and runs `BUTLER -i KEYFILE push STAGED USER/GAME:CHANNEL --userversion VERSION --if-changed`, stops at the first failure, and runs `butler status` again as the read-back: each channel's build id and version, for delivery and rollback.

### Keys

Every run works in a new 0700 directory (under `RUNNER_TEMP` when it is set) that is removed on exit, on SIGTERM and on SIGHUP. `KEYFILE` is a 0600 copy there of the key the checks read, so a later change to the persona's key file cannot reach the push. butler always runs by absolute path, with every `BUTLER_*` and `ITCHIO_*` variable (`BUTLER_HTTP_DEBUG` can log requests) and any variable whose value contains the key removed from its environment, and the key is passed only as the `-i` file. The API call sends it as an `Authorization: Bearer` header in-process and follows no redirect. Every line the tool prints, butler's output included, has any key it holds replaced by `[key]`, and an unexpected error prints as one redacted line, never a traceback.

### `--ci`

`--ci` is refused unless `GITHUB_ACTIONS` and `CI` are both `true`; local pushes never use it. The key comes from `BUTLER_API_KEY` and goes to butler through the work directory's 0600 key file. The registry and checks 2, 3, 7 and 9 are skipped; 4, 5, 6 and 8 run. `ITCH_PERSONA` must be set, as a literal in the workflow, to the config's persona. A secret bound to the wrong persona fails at check 4 before any upload.

### The guard

`butler_guard.py` installed as `butler` passes `version`, `help`, `validate`, `auditzip` and `diff` (and a bare `--version` or `--help`) to the real butler. `push` and `push-preview` are always refused: `itch-release` runs the real binary itself, after its checks, and will not run the guard. `login` and `logout` are always refused and point to `itch-release persona add`. Every other command, `status` and `fetch` among them, runs only when `BUTLER_API_KEY` is unset and every `-i` is the `key_file` of one persona in `personas.toml`; for `status` and `fetch` the target's user must be that persona's `itch_user`.

The guard finds the command the way butler's flag parser does. Only butler's global flags may come before it (`-h`, `-v`, `-V`, `-i`, `--assume-yes`, `--context-timeout`, `--ignore` and the hidden `--address`, `--json`, `--quiet`, `--compression`, `--dbpath`, `--user-agent`, `--no-progress`), clustered short flags are split as butler splits them, and an `@file` argument or a cluster after the command that may carry `-i` is refused. The installer writes the itch directory into the guard, so `$HOME` does not change what it trusts. `python3 butler_guard.py check -- ARGS` prints the decision for ARGS.

## Install

From game-dev, after writing `~/.config/itch/personas.toml` with the real butler's path:

```sh
python3 tools/install_itch.py              # itch-release and the guard into ~/.local/bin
python3 tools/install_itch.py --dest DIR   # elsewhere
```

Both files are swapped in with one rename each. The installer reads only `personas.toml`, never a key file or `butler_creds`, and refuses a registry `butler` that is a guard or reaches `DEST/butler` through `..` or a symlink. It refuses, before changing anything, when a `butler` in a `PATH` entry ahead of `DEST` would shadow the guard, and warns when `DEST` is not on `PATH`; `itch-release persona check` reports which `butler` is first on `PATH`. It replaces a `butler` that is a symlink or an earlier guard and refuses any other file unless `--force`, which keeps the old file as `.butler-replaced-STAMP`.

In a game, vendor the kit and run it from the repository root:

```sh
python3 tools/vendor.py itch-kit --game PATH                     # from game-dev
python3 vendor/game-dev/itch-kit/itch_release.py preflight       # in the game, or itch-release preflight
```

Keep `vendor/` out of shipped zips; check 7 catches it when the forbid list names what it carries.

## Test and gate

```sh
python3 -m unittest discover -s capabilities/itch-kit/tests
python3 -m unittest discover -s tests -p test_install_itch.py
python3 capabilities/itch-kit/demo.py              # preflight passes (exit 0)
python3 capabilities/itch-kit/demo.py --negative   # the build carries a forbidden name (exit 1)
```

`fixtures/fake_itch.py` serves a fake `/profile` and `/profile/games` on loopback and builds a throwaway home with two fake personas, `pen-name` and `real-name`. `fixtures/fake_butler.py` records each call's argv, environment names and `-i` file. `World.run_tty` runs the tool on a pseudo-terminal so check 9 is tested as the owner meets it. The fixture zips are deflated, as real builds are. The tests pin every refusal above, the guard's flag parsing, the environment stripping, the work directory's removal after SIGTERM, and that no key appears in argv, stdout or stderr.
