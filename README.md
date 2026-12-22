<h1 align="center">🦉 OGet</h1>

<p align="center"><b>Secure Multi-File Downloader</b><br/>
multi-URL · dry-run default · resume · proxy · rate limit · integrity reports · optional encryption</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000" alt="Platform Linux"/>
  <img src="https://img.shields.io/badge/Category-OCore-0a0a0a?style=flat-square&labelColor=b30000" alt="Category OCore"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000" alt="License GPL-3.0-only"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/Deps-requests%20%2B%20optional-0a0a0a?style=flat-square&labelColor=b30000" alt="Deps requests + optional"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-1.0-0a0a0a?style=flat-square&labelColor=b30000" alt="Version 1.0"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/OGet/releases/tag/v1.0"><b>⬇️ Download v1.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY** — Download only from sources you are permitted to fetch. Dry-run is the default; real downloads require `--live`. Unauthorised use is illegal.

---

## 📌 Overview

> 🔓 **OGet is fully open source.** The complete source code is published in this
> repository under the GNU GPL-3.0. Nothing is hidden: read it, build it, audit it.

OGet is a careful command-line downloader. It fetches one or many URLs
concurrently, but defaults to a **dry-run** (HEAD probe, no write) so you see
what would happen first. It resumes interrupted transfers, honours a proxy and a
rate limit, writes an integrity/checksum report, and can encrypt saved files.

---

## 💭 Why I built this

`wget`/`curl` are great until you want to pull a list of URLs at once, resume
cleanly, get a checksum report, and — crucially — preview exactly what will be
fetched and where it lands before committing. I wanted a downloader that is
safe-by-default (dry-run unless I say `--live`), gates external URLs, and
produces an integrity report I can hand over, without a pile of flags. That is
OGet.

---

## ✨ Features

- **Multi-URL** concurrent downloads (list or `--file`)
- **Dry-run by default** (HEAD probe, no write); `--live` to actually download
- **Resume** partial transfers; **proxy** and **rate-limit** support
- **Integrity / checksum** report and download **history**
- Optional **encryption** of saved files (via `cryptography`)
- Optional progress bars (`tqdm`) and UA rotation (`fake-useragent`)
- Interactive menu + non-interactive CLI

---

## ⚙️ Requirements

- **Linux**
- Prebuilt binary: no Python needed
- From source: Python 3.8+ and [requests](https://pypi.org/project/requests/)
- Optional: `tqdm` (progress bars), `cryptography` (encrypted downloads), `fake-useragent`

---

## 📥 Install / Download

**Prebuilt Linux x86-64 binary** — download `OGet` from the
[v1.0 release](https://github.com/owlsecx/OGet/releases/tag/v1.0):

```bash
chmod +x OGet
./OGet --help
```

**From source:**

```bash
git clone https://github.com/owlsecx/OGet.git
cd OGet
python3 -m oget --help        # run in place
pip install .                  # or install the `OGet` command
```

---

## 🚀 Usage

```bash
OGet                                         # interactive menu
OGet --urls https://host/a.bin https://host/b.bin --dry-run
OGet --urls https://host/a.bin --live --resume --verify
OGet -f urls.txt -o downloads/ --live
OGet --version            # print version and exit
```

`--help` lists every option.

---

## 🗂️ Project layout

A Python package (`oget/`):

```
LICENSE
README.md
pyproject.toml
.gitignore
OGet.desktop
oget/
oget/__init__.py
oget/__main__.py
oget/banner.py
oget/cli_non_interactive.py
oget/config.py
oget/core_download.py
oget/dependency_checks.py
oget/encryption.py
oget/entry_point.py
oget/help.py
oget/helpers.py
oget/history.py
oget/http_session_factory.py
oget/interactive_download_config.py
oget/main_menu.py
oget/modules.py
oget/rate_limiter.py
oget/run_downloads.py
oget/terminal_colors.py
oget/user_agent_pool.py
oget/worker_thread.py
```

---

## 🔍 Transparency

OGet is fully open source: the complete code is in this repository, so you can read
exactly what it does. **No telemetry, no analytics, no licence check-in.** It uses the Python standard library plus requests; tqdm, cryptography and fake-useragent are optional.
Verify it yourself — read the source.

Release signing, GPL compliance and vulnerability reporting:
[**TRUST.md**](https://github.com/owlsecx/owl-os/blob/main/TRUST.md)

---

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/OGet/issues). Pull requests are welcome.

---

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

🔗 [owlsec.org](https://owlsec.org)

---

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC

Released under the [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
