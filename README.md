# My CDs — Collection Web Page (Linux)

A simple static site that lists all the albums on your burned CD discs.  
Generated from a CSV, then published to GitHub Pages.

Works on normal Linux and Steam Deck (Desktop Mode).

---

## How it works

```
cds-songs.csv  →  musicpage.py  →  index.html  →  GitHub Pages
```

1. Keep a list of every song in `cds-songs.csv`
2. Run the Python script to build the web page
3. Upload `index.html` to GitHub Pages

The script never opens the music files themselves.  
It only reads the paths in the CSV to decide disc numbers and album names.  
The real files can live on a server, an external drive, or anywhere else.

---

## Files

| File | Location | Purpose |
|------|----------|---------|
| `cds-songs.csv` | `~/cds-songs.csv` | Master list of every song |
| `musicpage.py` | Your computer (e.g. `~/Downloads`) | Generates the web page |
| `index.html` | GitHub Pages repo | The site |
| `sw.js` | GitHub Pages repo | Optional offline support |

---

## Adding a new album / disc

### 1. Edit the CSV

```bash
codium ~/cds-songs.csv
# or
nano ~/cds-songs.csv
```

Add one row per song at the bottom. Match this style exactly:

```csv
/home/steve/cds/D14/RHCP Greatest Hits/01 - Under The Bridge.mp3,01,Under The Bridge,Red Hot Chili Peppers,Greatest Hits
```

**Columns (in order):**
1. Full path — must contain `/D14/` (or the next disc number)
2. Track number — `01`, `02`, …
3. Song title
4. Artist
5. Album name

The disc number in the path (`D14`) becomes **Disc 14** on the website.

### 2. Rebuild the page

```bash
cd ~/Downloads          # folder that contains musicpage.py
python3 musicpage.py
```

You should see:

```text
Wrote index.html with XXX songs
```

### 3. Upload to GitHub Pages

Copy the new `index.html` into your GitHub Pages repo and push.  
That is the only file you normally need to update.

---

## Burning a new disc (external drive)

1. **Copy the album folders** onto your external drive, using the same disc numbers as the CSV:
   ```text
   /run/media/steve/EXTERNAL/D14/
       RHCP Greatest Hits/
           01 - Under The Bridge.mp3
           02 - Give It Away.mp3
           ...
   ```

2. **Mount the drive** (usually automatic). Check with:
   ```bash
   ls /run/media/$USER/
   ```

3. **Burn the disc** with your usual tool:
   - **Brasero** or **K3b** (GUI)
   - or command-line tools such as `wodim` / `cdrdao` / `xfburn`

4. **Label the physical disc** with the matching number (`D14`, etc.)

5. **Regenerate and upload** the web page so the new disc appears in the side menu.

---

## Desktop launcher

Create a clickable icon on your desktop:

```bash
cat > ~/Desktop/Update-CDs.sh << 'EOFINNER'
#!/bin/bash
cd ~/Downloads
python3 musicpage.py
echo
echo "Done! index.html updated."
read -p "Press Enter to close..."
EOFINNER

chmod +x ~/Desktop/Update-CDs.sh
```

Double-click **Update-CDs.sh** on the desktop.  
A terminal opens, rebuilds the page, then waits for Enter.

> On Steam Deck: if it asks how to open the file, choose **Execute** or **Run in Terminal**.

---

## Useful commands

| Task | Command |
|------|---------|
| Edit song list | `codium ~/cds-songs.csv` |
| Rebuild page | `python3 musicpage.py` |
| Check CSV exists | `ls ~/cds-songs.csv` |
| See external drives | `ls /run/media/$USER/` |

---

## Notes

- No limit on number of discs or songs.
- Paths in the CSV do not need to exist on the machine running the script.
- Only `index.html` needs uploading when you add music.
- Keep `musicpage.py` and `cds-songs.csv` on your Linux machine; they are not required on the website.
