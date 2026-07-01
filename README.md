# rainmana's Claude Plugin Marketplace

Personal collection of Claude plugins, organized as domain bundles that
accrue skills over time. Install a bundle once; new skills arrive as
updates.

## Install (Claude Code)

```
/plugin marketplace add rainmana/rainmana-claude-skills
/plugin install music-production@rainmana-claude-skills
```

## Use in claude.ai (web/mobile/desktop chat)

Each skill is also packaged as a standalone `.skill` file on every GitHub
release (see the release assets). Download and upload to your claude.ai
profile via Settings → Capabilities → Skills.

## Plugins

### music-production

| Skill | What it does |
|---|---|
| `midi-seed-composer` | Composes original melody seeds to a musical brief and exports multi-track MIDI (Logic Pro) + a dry WAV render for Suno audio-input seeding. Encodes modal composition craft, contour/peak discipline, DAW import conventions, and seeding doctrine. |

Planned: `suno-prompt-craft`, `lyric-craft`.

## Repo layout

```
.claude-plugin/marketplace.json      # the registry Claude Code reads
plugins/
  music-production/
    .claude-plugin/plugin.json       # plugin manifest
    skills/
      midi-seed-composer/            # SKILL.md + scripts/ + references/
.github/workflows/                   # validation on push; .skill packaging on release
setup.sh                             # one-time personalization
```

## Maintenance workflow (Claude Code)

Clone the repo, open Claude Code inside it, and ask for changes — add a
skill to a bundle, bump versions, update references. Test locally before
pushing:

```
/plugin marketplace add ./
/plugin install music-production@rainmana-claude-skills
```

Conventions:

- One plugin per **domain**, not per skill. Skills live in
  `plugins/<domain>/skills/<skill-name>/`.
- New plugin = new dir under `plugins/` **and** a new entry in
  `.claude-plugin/marketplace.json` (CI enforces both directions).
- Bump the plugin `version` in `plugin.json` when its skills change;
  semantic versioning (MAJOR = behavior change, MINOR = new skill,
  PATCH = fix).
- Plugins are cached on install and cannot reference files outside their
  own directory — keep each plugin self-contained.
- Cut a GitHub release to get freshly packaged `.skill` files for
  claude.ai as release assets.
