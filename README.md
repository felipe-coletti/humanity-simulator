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

Tests, a test file per processor at a time:

```bash
python scripts/test.py
```

`python -m unittest` runs the same tests one after another.

## License

The source code is under the [MIT License](LICENSE). The art in `assets/` is not: its rights are reserved (see [assets/LICENSE](assets/LICENSE)).
