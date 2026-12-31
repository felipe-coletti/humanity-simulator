# Humanity Simulator

Civilization is not where the simulation starts. It is what comes out of
the relations between individuals, resources, needs, power and social rules.

A sandbox about how property, trade, rulers and the first economic
institution emerge among autonomous humans. You are an observer floating
over the map.

See the [design document](design/README.md) ([Português](design/README.pt-BR.md)).

## Running

```bash
pip install -r requirements.txt
python main.py
```

`python main.py <seed>` opens the world of a seed, without the menu; the seed is shown at the top of the screen.

Tests, a test file per processor at a time:

```bash
python scripts/test.py
```

`python -m unittest` runs the same tests one after another.

The code is checked by ruff, which CI runs along with the tests:

```bash
pip install -r requirements-dev.txt
ruff check
ruff format --check
```

## Releases

Publishing a release on GitHub builds the game for Windows, macOS and Linux and attaches a zip for each to it (`.github/workflows/release.yml`). Each zip holds the whole game in a single executable, made by PyInstaller, which builds only for the system it runs on; zipped, it keeps its permission to run on Linux and the links inside the app on macOS. The executables are not signed: Windows and macOS warn the first time one is opened. Only the Linux build has been run so far; the Windows and macOS builds and uploading the zips to itch.io or Steam have not been tried. To build one for the system you are on:

```bash
pip install -r requirements.txt
pip install -r requirements-build.txt
python scripts/build.py <version>
```

## License

The source code is under the [MIT License](LICENSE). The art in `assets/` is not: its rights are reserved (see [assets/LICENSE](assets/LICENSE)).
