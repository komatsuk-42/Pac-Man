# Git Statistics

The data in this document was aggregated using GitHub Copilot.

## Summary

- Total commits: 166
- Total pull requests: 59
- Active development days: 26

The commit total should count authored commits by the two project members,
excluding merge commits. The pull request total should count pull requests
merged into `main` in the final project history.

## Commits by Member

| Member | Commits |
|---|---:|
| kkitagaw | 82 |
| komatsuk | 84 |
| **Total** | 166 |

## Pull Requests by Member

| Member | Pull requests |
|---|---:|
| kkitagaw | 25 |
| komatsuk | 34 |
| **Total** | 59 |

## Active Days by Member

The number of distinct dates on which each member created at least one
commit.

| Member | Active days |
|---|---:|
| kkitagaw | 20 |
| komatsuk | 22 |
| **Total active days** | 26 |

## Commits by Message Prefix

| Prefix | Commits |
|---|---:|
| `feat` | 67 |
| `fix` | 62 |
| `chore` | 22 |
| `test` | 0 |
| Other | 15 |
| **Total** | 166 |

## Development Stages

The following stages classify the development retrospectively according to
the content of the pull requests. They do not represent the original
development plan or a strict sequence of implementation. Since this
classification is based on pull requests, it is an approximation and may not
be completely accurate.

| Stage | Period | Main content | Representative branches / PRs |
|---|---|---|---|
| Foundation | 2026-09-15 – 2026-09-21 | Scene transitions, parsing, maps, and input | `kkita/screen_transition` (#1), `kkita/parser` (#2, #16), `kkita/map_drawing` (#3), `kota/inputdetecter-enums` (#8) |
| Core gameplay | 2026-09-21 – 2026-10-02 | Player, enemies, stages, score, and game statistics | `kota/player` (#10), `kota/enemy` (#11), `kota/stage` (#18), `kota/game_stats` (#23) |
| Game extensions | 2026-10-02 – 2026-10-03 | Cheat mode, Extra Stage enemies, and game-over animation | `kota/cheat_mode` (#25), `kota/extra_enemy` (#33), `kota/gameover_animation` (#30) |
| Presentation and controls | 2026-10-02 – 2026-10-06 | Music, animations, and keyboard controls | `kkita/music` (#36), `kota/map_animation` (#29), `kota/interval_anime` (#42), `kkita/fix_keyhook` (#41) |
| Quality improvements | 2026-10-04 – 2026-10-16 | Imports, linting, naming, and encapsulation | `kota/fix_import` (#39), `kkita/lint` (#34, #46), `kkita/rename` (#44, #45), `kkita/encapsulation` (#48) |
| Documentation | 2026-10-08 – 2026-10-19 | Docstrings and project documentation | `kkita/documentation` (#50), `kota/docstring` |
| Packaging | 2026-10-18 – 2026-10-19 | Executable packaging and configuration path handling | `kota/packaging` (#51) |

## Daily Activity

The graphs below cover the final `main` history and merged pull requests
through October 19, 2026.

![Daily commits](commits-by-day.svg)

![Daily pull requests](pull-requests-by-day.svg)

## Counting Rules

- The final `main` history is the source for the completed-project statistics.
- Merge commits are excluded from authored-commit counts.
- Commit messages beginning with `feat:`, `fix:`, `chore:`, or `test:` are
  counted under the corresponding prefix. Other messages are counted as
  `Other`.
- Daily commits are grouped by commit date.
- Daily pull requests are grouped by pull request merge date.
- Pull requests are attributed to members based on the branch prefix.
- Active development days are the number of distinct commit dates in the
  selected history.
- Member active days are the number of distinct commit dates for each member.
- The daily graphs use the series `kkitagaw`, `komatsuk`, and `Total`.
- The statistics include the final `main` HEAD as of October 19, 2026. The
  statistics-document update itself is not included.