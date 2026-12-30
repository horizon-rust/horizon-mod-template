# Horizon Mod Template (Veinminer)

Official starter template for [Horizon](https://github.com/horizon-rust/horizon) code mods built on `horizon-mod-api` and the exact-build Mod SDK.

[Horizon](https://github.com/horizon-rust/horizon) · [Docs](https://playhorizon.dev/docs/) · [Modding Roadmap](https://playhorizon.dev/docs/modding-roadmap) · [Modding Book](https://github.com/horizon-rust/horizon/tree/main/docs/modding/src) · [Mod Registry](https://playhorizon.dev/mods)

> **Pinned Horizon build:** `a397cae`, Minecraft 26.4.1, 2026-12-28 ([SDK release](https://github.com/horizon-rust/horizon/releases/tag/sdk-a397caeaceaf33013856fcc42e439022effa5edb)).

## What's included

This template implements a complete, working **server-side Veinminer**: hold **Sneak** in Survival mode and break a connected ore vein (including stone + deepslate pairs) or tree log to mine up to 64 connected blocks at once.

- Every block is broken through `PlayerRef::destroy_block`, preserving vanilla tool checks, enchantments, tool wear, loot tables, statistics, exhaustion, and spawn protection.
- Drops and experience are collected via `Hooks::block_drops`, merged, and spawned at the mined block.

Because it uses only `horizon-mod-api` (no mixins or game internals), the exact same Rust source builds as either package kind:

| Target | Package kind | Built by | Trust model |
| --- | --- | --- | --- |
| **Native `.hmod`** | `kind = "native-mod"` | Horizon launcher against the signed exact-build SDK | Runs with user permissions (requires native-code trust) |
| **WebAssembly `.hmod`** | `kind = "mod"` | `cargo horizon-mod build --wasm` (`mod.wasm`) | Sandboxed (no native-code trust prompt needed) |

## Prerequisites

1. [Rust](https://rustup.rs) (`cargo`) and the [Horizon launcher](https://playhorizon.dev).
2. Install `cargo-horizon-mod` from the pinned Horizon commit:

```sh
cargo install --locked --git https://github.com/horizon-rust/horizon --rev a397caeaceaf33013856fcc42e439022effa5edb cargo-horizon-mod
```

## Quick start (native `.hmod`)

Click **Use this template → Create a new repository**, clone it, and fetch the pinned SDK into `.horizon/sdk/`:

```sh
rustup target add wasm32-unknown-unknown

# Fetch and verify the signed SDK into .horizon/sdk/ (gitignored)
cargo horizon-mod check

# Run unit tests and lints
cargo test
cargo clippy --all-targets -- -D warnings

# Pack target/horizon-mod/veinminer.hmod and verify the package
cargo horizon-mod build
cargo horizon-mod check target/horizon-mod/veinminer.hmod
```

Build and play it in a Horizon launcher instance:

```sh
horizon-launcher native-build . --instance "My Instance" --trust-native-code
```

## Building as WebAssembly (`.hmod`)

To build the exact same `src/` into a sandboxed `mod.wasm`:

1. Remove the `[native]` table from `horizon-mod.toml` (a mod carries `[native]` or `[wasm]`, never both).
2. Add the SDK pin to `Cargo.toml`:
   ```toml
   [package.metadata.horizon]
   sdk = "a397caeaceaf33013856fcc42e439022effa5edb"
   ```
3. Install the SDK's Rust toolchain with `rust-src` and build:
   ```sh
   rustup toolchain install 1.99.1 --profile minimal --component rust-src --target wasm32-unknown-unknown
   cargo horizon-mod build --wasm
   cargo horizon-mod check target/horizon-mod/veinminer.hmod
   ```
4. Copy `target/horizon-mod/veinminer.hmod` into your instance's `horizon-mods/` folder and enable it in `horizon-mods.txt` (`mod.veinminer:true`).

## Project layout

```text
horizon-mod.toml      # Mod identity (id, version, side) and pinned Horizon build
Cargo.toml            # Depends on horizon-mod-api from .horizon/sdk/
src/
  lib.rs              # #[mod_api::horizon_mod] Hooks impl (break_block + block_drops)
  vein.rs             # Pure vein-group definitions, 26-connected BFS, and unit tests
assets/               # Optional: client resources (textures, models, lang)
data/                 # Optional: server data (recipes, loot tables, tags)
tools/update_pin.py   # Moves the pins to a newer Horizon build
.horizon/sdk/         # Fetched & verified signed SDK (gitignored, never packed)
```

## Customizing for your own mod

1. Update `id`, `name`, `description`, `authors`, and `side` in `horizon-mod.toml` (`id` must match `[a-z0-9_]{1,64}`).
2. Update `name` and `description` in `Cargo.toml`.
3. Replace or extend `src/lib.rs` and `src/vein.rs` with your hooks — see the [Horizon Docs](https://playhorizon.dev/docs/) and [Horizon Modding Book](https://github.com/horizon-rust/horizon/tree/main/docs/modding/src) for available hooks, `Host` methods, Parts, attachments, and optional `[[inject]]` / `[[native.mixin]]` escape hatches.
4. Do **not** add a `rust-toolchain.toml`: the pinned Horizon SDK controls the toolchain that builds native and WebAssembly mods.

## Updating to a newer Horizon Nightly

```sh
python3 tools/update_pin.py            # Current Nightly build
python3 tools/update_pin.py <commit>   # Specific build with an SDK release (full 40-char commit)
```

This updates `game`, `horizon`, and `mixins` in `horizon-mod.toml` together along with the commit references in this README. Afterward, reinstall `cargo-horizon-mod` from the new pin (see [Prerequisites](#prerequisites)) and run `cargo horizon-mod check` to fetch the new SDK. To preview what a newer build changes for your mod first, run `cargo horizon-mod fits`.

In this template repository, [`update-sdk.yml`](.github/workflows/update-sdk.yml) runs daily and opens a pull request; in repositories created from this template it is a no-op.

## Publishing to `horizon-mods`

1. Verify your package: `cargo horizon-mod check target/horizon-mod/<id>.hmod`.
2. Attach `<id>-<version>.hmod` to a GitHub release of your repository.
3. Open a pull request on [horizon-rust/horizon-mods](https://github.com/horizon-rust/horizon-mods) adding `mods/<id>.toml` — see the [Submit guide](https://github.com/horizon-rust/horizon-mods#submit).

## License

[MIT](LICENSE)
