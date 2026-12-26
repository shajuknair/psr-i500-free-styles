# PSR-I500 Free Styles

Free accompaniment styles for students who practise on a **Yamaha PSR-I500**. Load one, play the chords with your left hand, and practise the melody with your right.

## Styles

| Song | Rhythm | Files | Tested on a keyboard |
|---|---|---|---|
| [Kanneer Poovinte](styles/kanneer-poovinte/) | 5/8 | `Kanneer.sty` (tabla and bass) | Yes, PSR-I500 |
| | | `Kanneer2.sty` (adds guitar and strings) | Yes, PSR-I500 |

## Load a style

1. Copy the `.sty` file to a USB flash drive. Put it on the drive itself, not inside a folder.
2. Plug the drive into the keyboard and hold **[FUNCTION]** for more than a second.
3. Press **CATEGORY [<<]** or **[>>]** until you see **Load STY**, then press **[0/EXECUTE]**.
4. Turn the dial to choose the file and press **[0/EXECUTE]**.
5. Choose a slot from **283 to 292** and press **[0/EXECUTE]**. This erases the style already in that slot.
6. Press **[0/EXECUTE]** again to confirm. Do not unplug the drive until it finishes.

## Play it

1. Press **[STYLE]** and choose your slot.
2. Turn **[ACMP]** on and press **[SYNC START]**.
3. Play a chord with your left hand. The rhythm starts and follows your chords.
4. Press **[MAIN/AUTO FILL]** to switch between Main A (lighter) and Main B (fuller).

Start slowly. Raise the tempo by about 5 after you play a section three times without mistakes.

## Other keyboards

The styles use the PSR-I500's own Tabla Kit 1. Other Yamaha models may load the files but play different drum sounds. If you try one, please tell us the model and the result.

## Make your own

You need Python 3 and one package:

```
pip install mido
```

Copy `tools/songs/kanneer_poovinte.py`, change the notes, then build and check:

```
python tools/build_style.py tools/songs/your_song.py styles/your-song
python tools/check_style.py styles/your-song/YourSong.sty
```

Renaming a `.mid` file to `.sty` does not work, because it lacks the section markers and chord rules a style needs.

## Add a style

- Give each song its own folder in `styles/`, with a short README: rhythm, tempo, chords and the keyboard it was tested on.
- Share only accompaniment you made yourself.
- Do not add song recordings, karaoke tracks, sheet music, melody files, or Yamaha's own styles and manuals.

## Licence

- Styles, previews and guides: [CC BY 4.0](LICENSE-STYLES.md)
- Scripts in `tools/`: [MIT](LICENSE)

These are unofficial practice rhythms. Song titles only say which song a rhythm suits; the songs belong to their owners. This project is not connected with Yamaha.

## References

- [PSR-I500 Owner's Manual](https://usa.yamaha.com/files/download/other_assets/6/1257786/PSR-I500_en_om_c0.pdf)
- [PSR-I500 Data List](https://usa.yamaha.com/files/download/other_assets/8/1255528/psri500_en_dl_b0.pdf)
