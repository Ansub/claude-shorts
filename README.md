# Claude Shorts — YouTube Shorts Editor for Claude Code

Recorded the opening line five times? Give Claude Code the whole clip. Claude Shorts keeps the last complete take, trims long pauses and adds word-by-word captions. You review the cuts and captions before it exports a 1080×1920 MP4.

I built this free, open-source skill for my own talking-head videos. [See how I edited a 95-second recording down to 53 seconds](https://ansubkhan.com/blogs/claude-shorts).

## Install from the terminal

With Node.js installed, run this in your project.

```sh
npx skills add Ansub/claude-shorts -a claude-code
```

Start a new Claude Code session in the same project and point it at your clip.

```text
/claude-shorts edit the newest clip in ~/Downloads
```

The first run installs the editing tools and downloads a Whisper model of about 3 GB. Already installed? Run `npx skills update claude-shorts` if you used the Skills CLI.

[Prefer to install from inside Claude Code?](#install-with-one-prompt)

## What you can edit

Start with one vertical video from your phone or camera. You can use the finished clip on YouTube Shorts, Instagram Reels and TikTok.

- **Cut retakes and filler words.** Review the transcript and approve the cut list before rendering.
- **Add captions.** Check spelling, timing and placement on a preview sheet.
- **Add screenshots and music.** Time an image to a spoken word and mix a local audio file under your voice, or keep voice only.
- **Export the Short.** Keep the original frame rate, target -14 LUFS and choose a thumbnail from your footage.

Your original recording stays untouched. FFmpeg, whisper.cpp and Python process the media locally on macOS, Windows and Linux. Claude Code access is separate. The editing tools need no additional API key.

## Install with one prompt

Open Claude Code and paste this:

```
Install the claude-shorts skill for me:
1. Clone https://github.com/Ansub/claude-shorts into ~/.claude/skills/claude-shorts
   (if it's already there, git pull instead). Install Git for my OS first if missing.
2. Read its README.md and SKILL.md so you know what it does.
3. Detect my OS: run setup.ps1 in native PowerShell on Windows (with -ExecutionPolicy Bypass),
   or `bash ~/.claude/skills/claude-shorts/setup.sh` on macOS/Linux. Install prerequisites for me;
   no WSL or manual Homebrew setup. The setup downloads a 3 GB speech model, so let it finish.
4. Refresh PATH and run scripts/check_setup.py with the private venv Python (Scripts/python.exe on
   Windows, bin/python elsewhere). Follow the OS commands in SKILL.md.
5. Tell me in a few lines what got installed, whether I need to restart Claude Code to see /claude-shorts,
   and the exact prompt to edit my first Short.
```

## Install by hand

1. Clone it into your Claude Code skills folder:
   ```bash
   git clone https://github.com/Ansub/claude-shorts ~/.claude/skills/claude-shorts
   ```
2. Run the one-time setup (installs the tools and downloads a 3 GB speech model):
   ```bash
   bash ~/.claude/skills/claude-shorts/setup.sh
   ```
   On Windows, use PowerShell instead:
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File "$HOME/.claude/skills/claude-shorts/setup.ps1"
   ```
3. Open Claude Code and type:
   ```
   /claude-shorts edit the newest clip in ~/Downloads
   ```

Claude walks you through it: confirm the clip, check the transcript, approve the cuts, check the captions,
pick music, pick a thumbnail. About 2 minutes of processing for a 1-minute clip on an Apple Silicon Mac;
Windows and Linux PCs without a GPU take longer (transcription runs on the CPU).

## Fonts

Captions use **Inter** and **Great Vibes** (both free). Want your own? Tell Claude the font name when it asks,
or drop a `.ttf` in `~/.config/claude-shorts/fonts/`. Your choice is saved in
`~/.config/claude-shorts/settings.json`, which can also change sizes and colours
(keys in `assets/caption-settings.json`).

## Good to know

- Made for vertical talking-head clips (1080x1920 output, your clip's own frame rate). Want ~10 Shorts cut from
  one long video instead? Use [long-to-shorts](https://github.com/Ansub/long-to-shorts).
- Works on macOS, Windows 10/11 x64 (ARM64 needs Windows 11), and Linux (Debian/Ubuntu, Fedora or Arch). Setup may ask for your OS password.
- For background music, use a local audio file you have permission to publish. Web links are not accepted.
- Add names Whisper keeps misspelling to `~/.config/claude-shorts/glossary.txt` (`Correct = wrong, wrong`).

Made by [Ansub Khan](https://www.youtube.com/@ansubkhan). [MIT licensed](LICENSE).
