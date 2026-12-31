# Simulator of the rise of civilization

**English** | [Português](README.pt-BR.md)

A living document. When a decision changes, update the matching section and add a row to the [decision log](#decision-log). Update the Portuguese version too: CI fails if a commit changes only one of them.

## 1. Concept

A sandbox game simulating economy and territory, about how civilization forms out of the power relations between autonomous individuals.

Society starts with no recognized land ownership, no institutional prices, no rulers and no subordinate workers. These structures emerge from the interactions between humans and from how resources are distributed.

The player is neither a human nor a civilization. It is an observing entity that can float over the map and follow the simulation.

The first scope is economic and territorial. More elaborate political systems are left for later versions.

## 2. World and resources

The world is two-dimensional, with terrain and objects laid out on a grid of tiles.

| Resource | Initial use |
| --- | --- |
| Stone | Making spears and other objects. |
| Wood | Making spears and other objects. |
| Wheat | Planting and food production. |
| Water | Hydration and production. |
| Bread | Food made from wheat. |

Humans get hungry and thirsty, so they need to obtain resources regularly.

The spear is the first weapon and needs stone and wood to be made. Its appearance introduces an asymmetry of power between individuals.

Wheat and trees have growth stages represented by sprites.

## 3. The rise of property and trade

### 3.1. Initial state

Humans are free to obtain resources. There are no rulers, no borders and no institution in charge of prices.

### 3.2. First ruler

1. A notices that no other individual has a weapon.
2. A obtains stone and wood and makes a spear.
3. A claims an area around a source of stone, initially with proposed dimensions of 10 × 10 tiles.
4. A imposes that one unit of their resource is worth five units of any free resource.

Territorial right arises, at first, from the ability to enforce a claim by force.

### 3.3. Balance of power

1. B trades with A to obtain the materials needed to make their own spear.
2. B claims an area around a source of wood.
3. A and B come to recognize each other's territories.
4. Their resources become equal in value to each other, while resources without a ruler are still worth five times less.

Example of relative values before the economic institution:

| Situation | Stone | Wood | Wheat | Water |
| --- | ---: | ---: | ---: | ---: |
| No ruler | 1 | 1 | 1 | 1 |
| A rules stone | 5 | 1 | 1 | 1 |
| B rules wood | 5 | 5 | 1 | 1 |
| C rules wheat | 5 | 5 | 5 | 1 |
| D rules water | 5 | 5 | 5 | 5 |

These values are barter ratios, not a currency.

Equality between armed individuals limits unilateral abuse, but does not stop attempts to gain the upper hand in negotiations.

### 3.4. Interdependence

C needs to negotiate with A and B to obtain a spear and can then claim the wheat area. D can follow the same process and claim the water.

| Ruler | Controlled resource | Dependency created |
| --- | --- | --- |
| A | Stone | Weapon making. |
| B | Wood | Weapon making. |
| C | Wheat | Food. |
| D | Water | Hydration. |

A and B must respect each other's interests to keep obtaining the materials for weapons. Both also depend on C for food and on D for hydration.

Power does not remove the rulers' material needs.

## 4. Labor and protection

Unarmed individuals can enter relations of dependency with armed individuals.

- A ruler offers protection in exchange for labor.
- Workers take part in extracting or producing resources.
- The ruler controls the resources the workers produce.
- Workers come to depend on access to the resources they need to survive.

Hierarchy arises from these relations, without humans having to start out in predefined social classes.

## 5. First economic institution

While one ruler can still impose prices on the others, no institution is needed. Once prices imposed by force fall on the rulers themselves and power is balanced among them, the rulers who would gain from prices by scarcity establish the first economic institution, if they are strong enough to impose it on those who would lose. Scarcity is an "impartial" criterion that serves the strongest founders.

Its role is to set the value of resources based on scarcity, replacing the arbitrary prices set by force.

It is society's first **impartial system**: the value of a resource does not depend on who its owner is or on their position, but on an impersonal criterion.

The institution does not make society equal. Rulers still control their territories and restrict workers' access to stone and wood to stop them from acquiring weapons and claiming property.

Impartial pricing and unequal property rules coexist.

The pricing formula is described in section 9, under Economic institution.

## 6. Processing and monopolies

The wheat ruler can sell only bread instead of wheat, keeping control over farming.

- Wheat can be planted and used to produce food.
- Bread is a consumer good that cannot be used to grow a new crop.
- Other rulers and workers depend on the food supply as long as they have no access to wheat.

This introduces the distinction between raw material and processed product, as well as the first food production chain.

The monopoly is not there from the start: it is a reaction. At first the wheat ruler trades wheat like any other resource. It starts trading only bread once a human from another territory uses wheat to plant. From then on, everyone trades bread in place of their own wheat.

Raw wheat is still food, as in real life: the grain is edible, only hard and poorly digestible.

## 7. Disobedience and territorial change

E, a worker of C, and F, a worker of D, can trade in secret, hide stone and wood, obtain weapons and try to take control of one of the resources.

The restrictions set by rulers are social rules, not physical impossibilities.

The simulation must distinguish:

- **Laws of the world:** determine what individuals are physically able to do.
- **Laws of society:** determine what individuals can do without breaking the rules in force.

The recognition of new owners and the consequences of territorial disputes are part of the world's economic evolution. More complex political interests can be implemented later.

## 8. Art direction and sprites

Minimalist top-down pixel art, with 16 × 16 pixel tiles as the proposed standard, natural colors with low saturation and simple silhouettes.

Terrain and objects are represented separately. Sprites for objects, entities and effects use transparency so they can be drawn over the terrain.

Sprites live in `assets/sprites/`, as PNG with transparency. Spritesheets are horizontal, with frames of equal width.

| Asset | Status | Role |
| --- | --- | --- |
| `terrain/grass.png` | Done | Natural terrain. |
| `terrain/dirt.png` | Done | Bare soil. |
| `terrain/water.png` | Done, animated | Terrain and source of water; 16 frames of 16 × 16. |
| `effects/rain.png` | Done, animated | Raindrop splash effect; 4 frames of 16 × 16. While it rains the world darkens, as under a black layer of 20% opacity, over 3 seconds of the world's time, and lightens as long when it stops; the HUD, the panels, the glow of the human in focus and the observer stay as they are. |
| `effects/rain_fall.png` | Done, animated | The rain falling: the water's sheet with each frame turned 90 degrees to the right, a transparent ground and the streaks in the water's darkest color; 16 frames of 16 × 16, each lasting 0.08 seconds. Repeated over the world tile by tile, fixed to it, and as clear as the world is dark, so it comes and goes with the darkening; the splashes fall over it. |
| `effects/snow.png` | Done, animated | Snow falling on Christmas: the rain's sheet with a single white pixel at the middle of each streak, the third of its 5; 16 frames, each lasting 0.25 seconds, drawn like the rain's, with no splashes. |
| `resources/stone.png` | Done | Stone. |
| `resources/tree.png` | Done, with stages | Renewable source of wood; 6 stages of 16 × 32. |
| `resources/wheat.png` | Done, with stages | Source of wheat; 3 stages of 16 × 16. |
| `items/spear.png` | Done | Spear, held to the side through the hand. Held straight up, facing or turned away from the viewer, it is the same art turned at screen size, in the holder's spear hand, 2 pixels from the center; then what covers it is drawn again over it: the body of its holder turned away, and whatever stands in front. In profile, a spear in the hand on the far side is drawn before the body, which covers part of it. Half the first humans are left-handed, drawn apart from the world's draws like their tones, so it never changes a story; a child of parents who share a hand has it too, and one of parents who differ has either, half and half. |
| `characters/observer.png` | Done, with directions | White, abstract observing entity; 4 frames of 16 × 16 (down, left, right, up). |
| `characters/human/adult/male.png` | Done, with directions and walk | A grown man; 3 × 3 frames of 16 × 16: rows facing down, right and up, columns standing and two steps (seen from behind, the other leg first), each step shown for 0.2 s while walking. Facing left is facing right mirrored. Four colors are painted for each human: the white shirt, (255, 255, 255), in its territory's color (its own, its ruler's, or, for an heir, a child too, the land it is to inherit), white for the free; the skin, (235, 217, 118), and the hair, (119, 95, 74), in its tones; and the outline, (40, 40, 40), white in focus. Each human has one of six skin tones and one of six hair tones, from the lightest: the first humans draw theirs, and a child draws each between its parents'; the draws are their own, from the seed and the human's number, and change no story. A map keeps them. The tones are in `src/rendering/sprites.py`, the draws in `src/simulation/agents/appearance.py`. |
| `characters/human/adult/female/female.png` | Done, with directions and walk | A grown woman, laid out and painted as `male.png`. |
| `characters/human/adult/female/pregnant.png` | Done, with directions and walk | A pregnant woman, shown from the pregnancy to the birth; laid out and painted as `male.png`. |
| `characters/human/child/male.png` | Done, with directions and walk | A boy, laid out and painted as the adults' sheets; smaller, with its feet on the bottom row, as a grown human's. |
| `characters/human/child/female.png` | Done, with directions and walk | A girl, laid out and painted as `child/male.png`. |
| `items/bread.png` | Pending | Newly proposed food product. |
| `objects/flag.png` | Done | Flag at the center of a territory whose store is not built yet; the white cloth takes the territory's color. 16 × 16. |
| `objects/market.png` | Done | The institution's building while it sets prices by scarcity, the market: a wooden house with a plank roof, a door and two windows; 3 × 3 tiles, 48 × 48. |
| `objects/bank.png` | Pending | The same building once the institution takes over credit, the bank; 48 × 48, on the market's base so it reads as the same building grown. Until it exists, the market is shown. |
| `objects/store.png` | Done | A territory's built store, 2 × 2 tiles; the flag on its roof is part of the sprite, and its white cloth takes the territory's color. 32 × 32. |
| `objects/grave.png` | Done | Grave left where a human died; 16 × 16. One per tile: if the tile is not empty, on the nearest empty one (dry land, no resource, no grave). Wheat planted on a grave grows twice as fast and, once ripe, has used the grave up: it disappears. What the human carried stays in it until taken. |
| `objects/wood_pile.png` | Done | Wood piled for a building; 3 frames of 16 × 16, shown from a quarter, from half and from three quarters of its cost, and nothing below a quarter: for a store (20 wood) at 5, 10 and 15, at its flag; for the institution (45) at 12, 23 and 34, where its building will rise. |

The number of growth stages in `src/simulation/world/resources.py` must match the number of frames in the resource's spritesheet. Sprites taller than a tile, such as trees, grow upwards from the bottom of the tile.

### Visual suggestions

- Rendering without interpolation (nearest neighbor).
- Water shifting horizontally by one pixel per frame, with the animation in sync across tiles; suggested initial interval of 200 ms.
- Raindrops with independent animations, varied positions and start times.
- Spear rendered separately from the human when equipped.
- Borders shown as colored outlines and/or semi-transparent fills generated by the graphics engine.

## 9. Technical structure

Python with pygame-ce, like the other projects. Simulation logic is kept apart from rendering and interface: nothing in `src/simulation/` imports pygame, so the world can be tested without a graphical environment (`python scripts/test.py`, which runs a test file per processor at a time; `python -m unittest` runs the same tests one after another). The game finds its own files from one place, `src/resources.py`: the project folder or, in a built executable, the folder it unpacks them to. A test that runs a whole world runs at least its first 20 minutes, so the story has time to unfold. The requirements hold exact versions and their hashes, and CI checks the code with ruff: names, the docs of what is public, silent exceptions and format, as [conventions](https://github.com/felipe-coletti/conventions) asks.

```text
project/
├── assets/
│   └── sprites/
│       ├── terrain/
│       ├── resources/
│       ├── characters/
│       ├── items/
│       └── effects/
├── src/
│   ├── settings.py
│   ├── game.py
│   ├── simulation/
│   │   ├── world/
│   │   ├── agents/
│   │   └── humanity/
│   │       ├── territory/
│   │       ├── economy/
│   │       └── institutions/
│   ├── rendering/
│   └── interface/
├── design/
├── tests/
└── main.py
```

The world is generated from a seed: the same seed always produces the same world. Water and dirt form irregular patches; trees, stones and wheat appear in clusters, with wheat near water. Every kind of resource appears at least once, because each one is the base of a future territory.

### Humans

For now humans only survive. Satiety and hydration start at 100 and fall over time; reaching 0 kills. At 55 or below, the human eats wheat or drinks water from its inventory; if it has none, it goes gather some, walking the shortest path around water. When nothing is urgent, it keeps a reserve of 2 water and 2 wheat, one more of each for every child it raises, and otherwise wanders and rests. What it carries beyond the reserve it eats and drinks until full, and what goes past 100 is lost; on Christmas it eats only a unit that fits whole. It keeps what it has to pay: nothing beyond the reserve is eaten while it gets the means to buy something or goes to buy it, nor the wheat it takes to plant; owing a store, it eats only while what is left still pays the debt at today's prices, unless it defies. While an item is dear, its price above its base (1 for a resource, its ingredients for a product), whoever may sell it keeps the surplus to sell instead; after the bread monopoly, rulers and workers may not sell wheat, so they eat it, and only a defiant worker keeps it, to smuggle. What a worker carries for the store is apart and never eaten. Over 16 seeds and an hour each: 310 alive instead of 254, 216 births instead of 103, 98 deaths instead of 41, 23 conflicts instead of 19 and 1639 trades instead of 735. Eating until full without weighing the price had given 401 births and 217 deaths. Every random choice comes from the world's seed, so the same seed replays the same story.

There is no scarcity yet: with 12 humans, food and water are plentiful and nobody dies. Pressure will come from claimed territories. The numbers are in `src/simulation/agents/common.py`; a human is in `human.py` and its behavior is split by subject into the modules beside it: needs, trading, labor, ruling, power, defiance, actions, knowledge and family.

### What humans know

A human knows only what it sees and what it remembers. It sees a rectangle around it as it is now: up to 40 tiles ahead, where it faces, 20 to either side and 10 behind. Everyone is born facing south, and turns only by walking. Of what left its sight, it remembers each resource as it last saw it, and expects a green plant to ripen in the time it needs; a harvest it did not see, it learns of only on seeing the place again. Nobody starts knowing anything beyond its sight.

Resources, water and land to claim are sought among what it knows; stores and territories once it saw their flag or store, besides its own and its ruler's; debtors, seed sellers and secret partners only while in sight. A challenger follows its rival while it sees them, and otherwise walks to the rival's store, giving up if the rival is not there. What a store holds, prices and credit are still known to all.

A free human, with no land and no ruler, lives where it was born, wandering near it. Its scarcity there is a moving average, over 600 seconds, of the time it spends going for food or water farther than 20 tiles from home; from 0.35 on there is not enough of it there, and home is no longer home: it wanders around wherever it is. After 300 seconds without a home, or 300 seconds in a row farther than 6 tiles from it, home becomes the last place it was well fed (satiety and hydration at 70 or more). Measured with the old fixed resources, over 16 seeds and an hour each, homes were lost 0 to 10 times a world; deaths went from 70 to 105, nearly all of them in one world, seed 8, where the story turned at the one home lost and the people grew to 48 on 23 wheat plants: a famine that nothing then kept from happening.

A human in need goes for a source it knows only if the need lasts the walk, the time to gather (2 seconds for wheat, 1 for water) and one second more (`ARRIVAL_SPARE`); eating and drinking take no time, and from a store only the second counts. The same spare counts when a walk checks the other need. If the need would not last, it explores, walking to the nearest place it never saw, or goes anyway once it has seen the whole map. Well fed (satiety and hydration at 70 or more) and with nothing to do, it explores with a chance equal to its ambition; otherwise it wanders within 5 tiles of home: its ruler's store, its own, or where it was born. The numbers are in `knowledge.py`.

### Gathering and inventories

These are laws of the world: they say what a tile yields, not who is allowed to take it. The numbers are in `src/simulation/world/gathering.py`, `src/simulation/world/resources.py` and `src/simulation/humanity/economy/inventory.py`.

| Item | Source | Work | Yield | Renewal |
| --- | --- | ---: | ---: | --- |
| Water | Tile next to water | 1 s | 2 | Never runs out. |
| Wheat | Mature wheat | 2 s | 2 | The plant goes back to its first stage. |
| Stone | Stone | 3 s | 1 | Each stone holds 8 units, then disappears. |
| Wood | Mature tree | 4 s | 3 | The tree goes back to its first stage. |

A human carries up to 10 units, whatever the items, and stands still while gathering. With a full inventory, food and water are consumed on the spot. Nobody gathers stone or wood yet: they will matter once someone wants a spear.

### Making and planting

Also laws of the world (`src/simulation/world/crafting.py` and `src/simulation/world/farming.py`). Anyone holding the inputs can make the product, wherever they are, standing still while working.

| Product | Inputs | Work |
| --- | --- | ---: |
| Spear | 1 stone + 1 wood | 5 s |
| Bread | 1 wheat + 1 water | 3 s |

Planting takes one wheat and places a wheat plant at its first stage on free grass or dirt. Bread cannot be planted.

| Food | Restores |
| --- | ---: |
| Bread | 50 satiety |
| Raw wheat | 30 satiety |
| Water | 40 hydration |

Humans eat bread before raw wheat, and turn wheat into bread whenever at least one water is left afterwards, so most wheat ends up as bread. Spears are made by whoever wants to claim territory, and wheat is planted by rulers (see Bread monopoly). A human holding a spear is drawn with it at their side.

To get food or water, a human takes from its own store or its ruler's if it reaches it before the need runs out, then gathers where it may, then buys, and only then walks to a store too far. When it is hungry and every wheat plant it may gather is still green, it weighs waiting: if the nearest green plant ripens, counting the walk there, before it could reach the nearest store selling food, it walks to the plant and waits beside it, and harvests as soon as it is ripe. If another harvests it first, it weighs again with what is left. Otherwise it goes to the store. Filling a reserve is never worth waiting for. Wheat ripens 40 seconds after a harvest.

Whenever a human sets out for a new place, on deciding what to do or on arriving and choosing what is next, it checks that its needs last the way at 2.5 tiles a second, counting what it carries. The need the walk is for does not count: going for it is the answer. If the other would run out before arriving, it gets that one first. In seed 966467917, #14 used to die of thirst at 24:37 halfway to wheat 112 tiles away; now it drinks first.

### Territories

Each human is born with an ambition from 0 to 1, drawn from the seed and squared, so most have little and a few have a lot. It is a trait, not a social class. When calm, a human may decide to seek power, with a chance proportional to its ambition. It then gathers stone and wood outside other territories, makes a spear and claims a 10 × 10 square around a free source: a stone, a tree, wheat or a shore. It claims the resource with the fewest rulers, in the order stone, wood, wheat, water on a tie, so the first ruler tends to take stone, the second wood, and so on, as in section 3.

- Only the armed claim, one territory each. A claim happens only if its whole square is free: claiming over another ruler's land would mean armed conflict, which does not exist yet. Squares may touch.
- Between the armed, recognition is automatic. Land already ruled is taken only by force (see Conflict and change of ownership).
- **Law of society:** nobody gathers in someone else's territory. Walking through is allowed. Humans obey; disobedience comes later.
- A territory ends when its ruler dies, and its tiles are free again. Transferring a territory to someone else is ready for disobedience.
- **Growth:** when calm, a ruler may decide to grow, with the same chance proportional to ambition. It goes in person, armed, to a free source of its own resource. Land next to its own comes first: it takes the nearest source from which it can grow without a gap, and adds the largest rectangle, up to 10 × 10 around the source, that touches its territory and takes no one else's land. That way it can also close narrow strips between territories. Only without such a source does it add a separate piece, and then only a whole free 10 × 10 square. A territory may end up in separate pieces; its store stays at the first center. It stops growing once no source is left that it can take.

Each territory has a color, shown as a semi-transparent fill and a border; a ruler's outline takes that color. The code is in `src/simulation/humanity/territory/`.

Without barter, claims decided who lived: in some worlds every wheat field ended up inside a wheat territory, and everyone else starved within minutes, the stone, wood and water rulers included. Power does not remove the rulers' material needs (section 3.4). Barter is what keeps them alive.

### Barter and prices imposed by force

A resource with a ruler is worth 5; one without is worth 1. Prices are the same for everyone, so between rulers their resources are worth the same, as in section 3.3. Products are worth their inputs: bread is wheat plus water, a spear is stone plus wood. The code is in `src/simulation/humanity/economy/`.

- **Store:** each territory has a store at its center, marked by a flag. The ruler keeps it stocked with 20 units of their resource (under the institution, 20 times its price, up to 200), takes from it what it needs to eat and drink, and carries 2 stone or wood to pay for what it buys. A ruler with nothing to pay with goes home to take it from the store. Payments go into the store, which has no limit: wealth piles up.
- **Buying:** a human who cannot gather food or water where it may goes to the nearest store that has some and buys up to its reserve. It pays with the goods that cover the price with the least overpayment, then the fewest units; there is no change. Food is never paid with food, nor water with water, and spears are never offered.
- **Paying without money:** a human with nothing to offer gathers free resources (water, wood, stone, wheat, in that order) to pay with. Once all four resources have rulers, the unarmed have nothing left to offer: that is where labor for protection comes in (section 4).

The worlds that collapsed without barter now survive. Trades stay rare while free resources remain: only those who cannot gather buy.

### Labor and protection

Nobody chooses to work for someone else out of preference. Rulers want workers, since workers add to their wealth, and offer keep: food and water from their store. A ruler offers whenever their store has both.

- **Hardship:** each human tracks the share of its recent time (about 2 minutes) spent paying to survive: gathering to pay, or walking to buy food or water. A purchase that fails adds 0.25. The HUD shows it beside ambition.
- **Accepting:** an unarmed human without a territory whose hardship reaches 0.5 goes to the nearest ruler offering keep and becomes a worker.
- **Last resort:** a human whose need is urgent and for whom nothing else works (it cannot gather, cannot buy and has nothing free to gather to pay with) still goes to the nearest store that has what it needs, and the ruler accepts it there. Keeping a reserve is never reason enough.

- **Protection:** there is no violence yet, so for now protection means being allowed to work inside the territory and having access to the store to survive.
- **Work:** when calm, the worker gathers the ruler's resource inside the territory, and carries all of it to the ruler's store. A ruler with workers stops working.
- **Keep:** inside the territory, the worker takes from the store food and water up to its reserve, nothing more.
- **First shortage:** a worker who accepted keep knew the store could run short. The first time it must pay for its own food or water, its hardship does not grow: paying counts as not paying, and a failed purchase adds nothing. This lasts until the store keeps it again; from then on, every shortage counts. Only a worker who accepted the offer has it: not one taken, bound by debt or employed as an heir's mother.
- **Law of society:** in the ruler's territory, the worker gathers only for the store, never for itself.
- **End:** if the ruler's store cannot feed the worker and nothing else works, the worker leaves and looks for another ruler. When the ruler dies, the workers are free.
- Workers do not seek power while employed; they break away only by disobeying and arming themselves (see Disobedience).

Workers are drawn with the color of their ruler's territory.

Without recruitment, labor appeared only once territories had grown over every free source of what the unarmed need. Water is the last to be taken: lakes have hundreds of shore tiles. In 30 seeds over 60 minutes, workers appeared in only 3, after 32 minutes. Growing next to their own land alone did not change that, and survival fell from 305 to 282 of 360: as water was fenced in faster, humans died of thirst or hunger on long trips instead of joining a ruler.

With recruitment, in the same 30 seeds, workers appeared in 28, 76 humans in all, the first between 6 and 57 minutes (median 14). None left their ruler. 336 of 360 humans survived. The institution, founded in 29 seeds between 191 and 1223 seconds, still usually comes before labor.

### Economic institution

Once a second, the rulers check three conditions together: there are at least 3 living rulers; a living ruler has lost at least 40 buying from other rulers, so prices by force fall on the rulers themselves; and no ruler, with its armed guards, would beat all the others together with a chance above 0.5, as in a fight. The loss of each purchase between rulers, before the institution, is its price by force minus its worth by scarcity at that moment: bread, imposed at 10 and worth 2 to 6 by scarcity, is a loss; stone, imposed at 5 and worth 20 to 128 as it runs out, is a gain. Then each ruler compares its share of the rulers' wealth, its store and what it carries, at prices by force and at prices by scarcity. Those whose share grows with scarcity are the founders; they found the institution once their rulers and armed guards together would beat those whose share shrinks, again with a chance above 0.5. Free humans and workers do not count. It outlives its founders.

Before, it was founded the moment each of the four raw resources had a ruler, with every ruler as a founder. Then, for a while, a single purchase between rulers was enough: over 8 seeds and 60 minutes, it was founded in 5 worlds between 631 and 1404 seconds, once after a purchase of stone that left the buyer better off, and twice after a purchase followed by no other for 30 to 40 minutes. With the accumulated loss, over the same seeds it was founded in 3 worlds, between 1241 and 1969 seconds, by 3 to 5 of 7 to 9 rulers, the loss coming from buying bread under the monopoly. In 2 worlds no ruler ever bought from another. Against the single purchase, trades went from 1435 to 1889, survivors from 193 to 174, workers from 68 to 56 and births from 124 to 123.

- **Scarcity:** the price of a raw resource comes from how many units of it exist in the world, counting every store and every living human's inventory. The most abundant resource costs 1; each other costs the most abundant count divided by its own count. A resource with no units counts as 1.
- **Products:** bread and the spear cost the sum of their inputs (wheat + water; stone + wood).
- **Impartial:** the price no longer depends on who owns the resource; the force multiplier ends.
- **Unequal:** workers may no longer buy stone or wood, so they cannot make a spear and claim land. They still gather them as payment for other goods.

The HUD shows whether prices are set by force or by scarcity, with the founding time.

#### The institution's building

Founding the institution does not change prices yet: it is built to set them, and prices by scarcity hold only once its building stands. Its founders split its cost, 45 wood (a store's 20 times 9 tiles over 4), by how much each one's share of the rulers' wealth grows from prices by force to prices by scarcity, the remainders going to the largest fractions. The wood is piled on the free tile, outside every territory, nearest the middle of the founders' stores. Each founder's part comes from its store: its first worker who is not a guard, or else its first guard, takes it from the store and carries it to the pile, as long as the store has food and water to keep them; otherwise they fend for themselves and the founder carries it, as it does with no one working for it; with no wood in the store, it gathers wood for the store first. Workers do it after the wood for their own store's building, a guard leaves its escort for it, and rulers do it before restocking. Whoever inherits a founder's land inherits its part; the part of a founder who no longer rules is split among the others still ruling, by what they gain. With all the wood, the institution is built on the free site nearest the pile, outside every territory: 3x3 tiles and a door below the middle, walkable and with nothing on them. Its two lower rows block the way and the upper one can be walked through. No territory can claim its tiles. It never falls. Credit passes to it only once it is built, at the first default after that.

Over 16 seeds and 2 hours, the institution was founded in 11 worlds, between 1109 and 2896 seconds, and built in all of them, from 202 to 4279 seconds after founding (median 975). Before guards and founders could carry, one world never finished: a founder's store had no food or water, so its only worker spent its time fetching water and buying bread and never worked. If no founder were left ruling, the missing part would go to no one and the institution would never be built. The building is drawn in code until it has a sprite of its own, `assets/sprites/objects/institution.png`; before it, the pile is drawn as logs. The code is in `src/simulation/humanity/institutions/building.py`.

Over 60 minutes in 10 seeds, the institution was founded in 9, between 191 and 487 seconds. Workers pile wheat into their ruler's store (hundreds of units, over 2000 in one seed), so wheat becomes the cheapest resource, while water, which only its ruler stocks and only up to 20, reaches prices of 42 to 82. In 8 seeds 10 or 12 of the 12 humans survived; in seed 0 only 3 did, most of them workers of the wheat ruler who died of thirst: their employer's store had only wheat, and the stone they gathered to pay could not cover the price of water.

So a ruler stocks according to the price: under the institution, the target is 20 times the price of their resource, up to 200. A dear resource draws supply, as owners would want to sell more of it. Rulers with workers do not restock; their workers fill the store.

A human pays all at once, with what it carries, and there is no change. When a good costs more than someone can carry of the cheapest one, it cannot be bought at all: in one seed three stone rulers starved holding 9 water while wheat cost 9.77. Credit at the store now solves this, and the institution takes credit over at the first default (see Credit).

Over 30 seeds and 60 minutes, with the stock following the price and no claims over others' land: 305 of 360 humans survived (287 before both changes), no world fell to 6 survivors or fewer (4 before), and the highest raw price was 16.7 (82 before). Labor became rare: workers at 60 minutes in 3 worlds (22 before). Each change reduces it: with fuller stores buying is easier, and without overlapping claims some shore stays free for good, so the unarmed can always drink and buy food with water.

### Bread monopoly

- **Planting:** wheat is planted wherever it runs short. Anyone plants where it farms, when the wheat plants it knows there, ripe or growing, are fewer than one for each one it feeds: a ruler in its land, for itself, the children it raises and its workers; a worker in its ruler's land, counting its ruler's; a free human on unclaimed ground within 20 tiles of home, for itself and the children it raises. A plant ripens in 40 seconds and yields 2 wheat, nearly twice what one eats in that time; one each leaves room for the walk to it. Besides, while another's land has wheat, a ruler with none in its land plants in its own whatever there is, to stop depending on it. It plants only the wheat it can spare: what it carries beyond its reserve, or what the store holds beyond its stock target. With no wheat at all and none free, that ruler buys seeds (see Seeds). There is no limit on the field but the wheat and the free tiles: workers harvest the wheat into the store as well as the territory's other resources, so a good harvest is planted again. It plants on a grave first, where wheat grows twice as fast, and otherwise on the nearest free tile. It walks only to a tile it saw free, as far as it remembers, as it remembers resources; a tile taken meanwhile is seen on arriving, and the next one is tried. Over 16 seeds and an hour each, deaths went from 70 to 41, conflicts from 34 to 19 and trades from 2865 to 735; the institution was founded in 5 worlds instead of 10.

  Without the old limit of 4 plants, over 30 seeds and 60 minutes, the largest field in a world reached 64 plants on average (8 before), up to 98, nearly a whole territory. The monopoly began earlier (348 seconds on average, 422 before), bread cost 2.75 at the end (3.00), trades fell from 5915 to 4143, since fewer humans had to buy food, and 318 of 360 humans survived (310).
- **Seeds:** a rival ruler with no wheat in its territory, none in its store and no free wheat to gather buys seeds from the free: it walks to the nearest free human who would sell and buys one wheat, paying from what it carries or fetching the payment from its store first. The free sell wheat beyond their food reserve for any fair payment, and wheat from the reserve only for a food that feeds more than wheat (today, only bread). The trade happens within 2 tiles of the seller, who may be walking. It is rare: in 30 seeds over 60 minutes, 7 seeds were bought, in 5 worlds; rivals usually have wheat in their store from payments.
- **Trigger:** the first time a ruler of another resource plants, the monopoly begins, for good.
- **Trade:** rulers and their workers stop trading wheat. No store sells it and they do not pay with it; whoever has wheat can still eat or plant it. Only bread is sold. The monopoly is the rulers' decision, not a law of the world: a free human, with no territory and no employer, still pays with wheat to survive, bread included: the seeds it trades end up in the stores, where rival rulers plant them. No store sells wheat back, so paying for food with food cannot go round in circles. It rarely happens: wheat counts toward a human's food reserve, so whoever carries it eats it before buying. In 6 seeds over 60 minutes, free humans paid with wheat twice in all.
- **Bakers:** each ruler and their workers turn the store's wheat into bread with the store's water (3 s per bread), up to the stock target for bread. With no water in the store, they gather water for it.
- **Scarcity:** each bread counts as the wheat and water in it. Without this, baking made wheat look rare: in one seed bread reached 20.7, more than anyone could carry to pay, and four rulers starved while the wheat store held 36 loaves.

The HUD shows when the monopoly began, on the line below the prices.

Over 30 seeds and 60 minutes, the monopoly began in 29, between 187 and 760 seconds, usually around the time of the institution. Graves were almost never planted on: most lie outside territories. 341 of 360 humans survived (336 before the monopoly), workers appeared in 25 worlds (28 before), and at 60 minutes bread cost 3.6 at the median, at most 6.8.

### Disobedience

The rules of society can be broken; the laws of the world cannot.

- **Who:** at each decision, a worker may become defiant, with a chance of 3% times its ambition plus its hardship: the ambitious want power, those who struggle want to survive. Once defiant, it stays so until it is caught or armed.
- **Hiding:** while working, a defiant worker keeps for itself one unit of each stone or wood it gathers for the store.
- **Gathering for itself:** it gathers food, water, stone and wood for itself inside its ruler's territory.
- **Getting what is missing:** the stone or wood its ruler does not produce, it gathers where free; otherwise it trades in secret with a defiant worker of another ruler, who carries what it hid; otherwise it buys it in secret from another ruler's store, although workers may not buy stone or wood; and last it steals it from another ruler's land. The owner of that land, or its guards, may see the theft within 5 tiles and take back what was stolen. It never pays with the stone or wood it keeps for its spear.
- **Arming:** with stone and wood, it makes a spear. Armed, it serves no one: it leaves its ruler and seeks power like any aspiring human.
- **Caught:** a ruler sees a broken rule within 5 tiles. It takes into its store the stone and wood the worker carries and sends the worker away.

The HUD shows, on a line of its own, the rules broken, the workers caught, the secret trades and buys and the thefts, and marks defiant workers.

Over 30 seeds and 60 minutes, 44 of 97 workers became defiant, 113 rules were broken and 23 workers were caught. 20 workers armed themselves and left their ruler; in the 4 seeds checked where it happened, all 11 claimed a territory, since free land still existed. 325 of 360 humans survived (333 before).

At first no secret trade ever happened. The missing stone or wood was almost never free: its sources lay in other rulers' territories, and gathering failed 452 times in 460. Workers of other rulers never carried any either, since they hand everything to the store at once; only rulers did. Defiant workers were stuck, and kept working. With buying in secret and stealing, over 30 seeds and 60 minutes, 21 workers became defiant and 13 bought in secret; 10 were caught and 13 armed themselves. Trades between defiant workers and thefts did not happen: a store always sold what was missing. 310 of 360 humans survived.

### Conflict and change of ownership

- **Who fights:** a worker who arms itself turns on its own ruler at once, and so does a guard who becomes defiant. Any armed human without a territory and with no free land left to claim challenges the nearest ruler of what it needs most (wheat when hunger is lower, water when thirst is).
- **Strength:** individual. Each human is born with a strength between 0.5 and 1.5; a spear doubles it, and hunger or thirst lower it, down to half at zero.
- **How:** the challenger walks to the ruler and fights on reaching them. Hand-to-hand, fighters face each other one on one, allies first and leaders last; each duel is won with one's share of the two strengths, and its loser dies. The fight ends when one side has no one left.
- **Allies:** anyone within 5 tiles of the ruler may take a side: the one that gives them the most they can expect to gain, the chance of winning and living times what the winner gives them, against the chance of dying. A place to work is worth 1, and dying costs 1. Workers keep their place whoever wins and stay out; a ruler's guard keeps theirs only by defending.
- **Outcome:** the loser dies and is buried. A winning challenger takes the whole territory, store and workers included. Guards who stood aside are sent away; surviving allies serve the winner, as guards if it would still beat them all. Recognition is automatic.

### Guards

- **Who:** a ruler arms the weakest of its workers whom it would still beat together with all its other guards, so it stays the strongest. The spear is made from stone and wood of its store, or gathered.
- **What they do:** they escort the ruler, within 2 tiles, instead of working; they keep watch, seeing broken rules within 5 tiles like the ruler; and they may fight for the ruler, if it is in their interest.
- **Defiance:** a guard may become defiant with the same chance as a worker. Already armed, it turns on its ruler at once; a pregnant guard, who would fight at half strength, waits for the child to be born, and so does a guard whose child its ruler is carrying; the decision holds only while it still guards that ruler. Anyone who would challenge a ruler pregnant with its child waits too, to keep its line; others do not wait.

The HUD counts conflicts, owners changed and guards on the society line, shows each human's fighting strength and marks guards. A guard who bakes bread does not turn on its ruler: only making a spear does.

Over 30 seeds and 60 minutes, rulers armed 36 guards in 17 worlds, never more than 2 at a time. There were 30 conflicts and 16 gave a territory a new owner. 16 were started by guards turning on their ruler, 12 by armed workers and 2 by armed humans without land. One guard defended its ruler, one joined a challenger against it and 4 stood aside and were sent away; 2 free humans took a side. 310 of 360 humans survived. These numbers include credit, secret buying and a fix: a guard who baked bread used to turn on its ruler as if it had just armed itself, which made earlier counts of fights started by armed workers include some guards.

### Credit

Every store keeps an account for each human: credit when they paid more than the price, debt when they paid less. Accounts belong to the store: they pass with it to a new ruler, and die with the debtor or with the territory.

- **Paying:** credit at the store pays first. Paying more than the price leaves the difference as credit, the change that barter never gave.
- **Owing:** whoever cannot pay may buy on credit if the ruler, or one of its guards, would beat them; a guard of the ruler, only if the ruler would. Rulers of other territories never owe. The buyer pays what it has and owes the rest; one debt at a time.
- **Collecting:** a debt falls due 180 seconds later. The ruler walks to the debtor, if it can still make them pay, and takes everything they carry, spear included, into the store. What is still owed, the debtor pays working for the ruler: each unit it gathers pays its price, and the debt paid, it is free again.

**The financial institution.** There is still one institution per map: at the first default, a debt fallen due that its ruler can no longer collect because the debtor became too strong, the economic institution takes over credit as well. Defaults before it exists are only counted.

- **One account per human,** valid at every store: credit earned at one store pays at another, and a debt at one store means no credit at any.
- **A limit:** no one owes a store more than a worker would pay gathering its resource until the debt falls due: 8 units a minute, as measured, times 180 seconds, times the resource's price.
- The store that sold on credit still collects, by force, and debts owed to a territory end with it. There is no interest.

The HUD shows on its own line who keeps credit, the debtors and the defaults, and a store's accounts on its tile.

Over 30 seeds and 60 minutes there were 545 sales on credit in 27 worlds and 172 debts collected. Almost every collection paid the debt in full: only one debtor had to work it off. Trades went from 3153 to 5649, workers from 99 to 80 and survival from 314 to 316 of 360; credit is now a way to survive besides working for a ruler.

With the financial institution, over the same 30 seeds there were 9 defaults, and the institution took over credit in 6 worlds, between 845 and 2853 seconds; one world without an institution had 3 defaults. The limit never refused a sale: debts stay small, at most about 6. 546 sales on credit, 165 collections, 5566 trades and 316 survivors: almost nothing else changed.

### Births and heirs

Half the humans are female, half male. A well-fed female (satiety and hydration at least 70) within 2 tiles of a well-fed male may become pregnant, with a chance of 2% a second while they stay near; pregnant, she gets hungry and thirsty 1.5 times as fast. When more than one well-fed male is near, a female with ambition below 0.5 mates with the first of them, in the order humans came into the world; from 0.5 up, the father is drawn among them with a chance in proportion to strength times ambition, and with no ambition among them, any of them. Nobody seeks a partner: only those already near count. Over 8 seeds and 60 minutes, only 19 of 134 conceptions had more than one male near, and in 16 of them the father was the strongest and most ambitious. The child is born 120 seconds later, where the mother stands, and she cannot be pregnant again for 300 seconds. The child's strength and ambition are its parents' average with some chance.

Close kin are parents, children and siblings, half siblings included. Between them, and between a child and whoever raised it, the chance of conception is not drawn until 100 seconds after the younger grew up; until then, such a male nearby does not count among the possible fathers. Nobody keeps away from anyone: they walk and stay together as before. Someone who raised a child without being its parent only has this wait. After that, a child of kin has a 25% chance of being born weaker, with its strength and ambition halved, and the history says so. So kin may refuse each other when a conception comes: a ruler, male or female, with no living heir always refuses; one with an heir refuses 25% of the time, the chance of a weaker child; anyone else refuses half as often, 12.5%. Refused, the chance passes, and may come again.

Hardship weighs on conception too. When one comes, each of the pair refuses with a chance equal to its own hardship, the share of its recent time spent paying to survive; for one without hardship nothing is drawn, so those who do not struggle conceive as before. Few are refused: those who pay to survive are seldom fed enough to conceive at all. Over 16 seeds and 60 minutes, survivors went from 322 to 336 and births from 247 to 243.

A ruler's first lover is the other parent of its eldest child, a child on the way counting after those born; when that lover dies, the place passes at once to the other parent of the next child, in the order they were born, and stays empty only while none of them lives. While that lover lives, the ruler takes anyone else only if it would beat the lover armed, with its own guards beside it, with more than a 50% chance; a female ruler counts herself pregnant, at half strength, since the lover could turn on her while she carries the other's child. With the first lover itself there is nothing to weigh. Over 16 seeds and an hour, rulers refused 12 times, 10 of them female; births went from 120 to 106, survivors from 232 to 224 and deaths from 80 to 74, almost all from stories that parted after a single refusal: in seed 8, one refusal at 8.9 minutes, and 16 births became 9.

- **Childhood:** for 300 seconds the child follows whoever raises it, its mother, and eats and drinks from what she carries, within 2 tiles of her. It does not work, trade, buy on credit or fight. If she dies, it gathers what it needs alone. Grown, it takes her position: a worker of her ruler, or free.
- **Pregnancy:** a pregnant female or a child fights at half strength, does not take sides and does not seek land. That is why sons are preferred as heirs.
- **The heir:** a ruler's eldest living son or, with no son, its eldest living daughter, who loses the place when a son is born. The ruler employs the heir's mother: it gains a worker and a caretaker for the child. If she works for another ruler, it acquires her labor by force if it and its guards would beat that ruler and its guards, and otherwise pays her labor's worth from its store: what a worker gathers in 180 seconds, about 24 units of her ruler's resource at its price. Without the means to pay, she stays. A grown heir working for another ruler is brought the same way.
- **Alliance:** two rulers whose heirs are of one line are allies while both heirs live: the same heir, a child of both, or one heir the mother or father of the other. Whoever inherits, the line will hold both lands, so the fall of either is the other's loss. Without the second case, a ruler's adult heir who was also the mother of another ruler's heir was traded back and forth by the two every step: 942 trades in 15 minutes in one seed; over 8 seeds and 60 minutes, there are now 5. Neither takes the heir from the other; it stays where it is. Rulers never challenge each other, so allies do not either. In a fight near one of them the other takes its side, counting the land as worth 3 places, as the heir does. Their stores sell to each other on credit, and those debts are not collected by force nor counted as defaults. The heir inherits each land when its parent dies, adult and armed, and with both unifies them: one territory with both resources, its pieces apart if they do not touch, and one store, at the center of the first, holding what both held and their accounts. Workers gather whichever resource the store is shortest of, for its stock target.

A territory is not limited to one resource: any source inside it, a stone, a tree, wheat or a tile by the water, is its ruler's, gathered by the ruler and its workers and sold at its store. Its ruler owns all of it, but only inside its land: every resource with a source there counts as ruled, for prices by force, for the bread monopoly and for who plants for want of wheat; the land still grows over more of what it was claimed for. Until 2026-12-28 only what it was claimed for, or inherited, made a resource ruled. Over 8 seeds and 60 minutes, territories produced 2.2 resources on average; trades went from 1248 to 1584, survivors from 160 to 151, workers from 70 to 61 and births from 145 to 115. In one world there was no trade at all: its 9 rulers had what they needed inside their land.

Flowers grow in groups across the grass. A picked flower is gone, and every 60 seconds each flower has a 0.1 chance to sow another on a free grass tile next to it; with none left, they never come back. Nothing limits their number but picking. Two flowers make a fertilizer in 3 seconds. Wheat planted with fertilizer grows 1.5 times faster until its harvest, slower than on a grave (2 times), and the fertilizer shows on the ground under the wheat. Flowers are worth gathering only in a territory that plants wheat: its ruler and workers gather them into the store, and the ruler fertilizes as it plants. A free human gathers whatever earns most per second of work at current prices, fertilizer included, so it makes fertilizer to sell only when fertilizer pays. Over 7 seeds and 3 hours, flowers grew by about 100 every 30 minutes, reaching 380 to 712 where few picked them; in 3 populous worlds, picking brought them down to 37, 4 and none. 115 fertilizers were made, 104 by rulers, 8 by workers and 3 by free humans.
- **Inheritance:** when the ruler dies, the territory passes to the heir only if the heir is an adult and armed; otherwise it ends. The ruler's workers pass with it.

None of this is a bond: a ruler wants an heir because the heir is the one ally whose interest is the ruler's land.

The HUD counts births, shows each human's sex, mother and heir, and draws children smaller.

Over 4 seeds and 60 minutes there were between 88 and 174 births per world, and the population grew from 12 to between 16 and 111. Over longer runs it grows faster still, up to 328 at 3 hours 45 minutes in one world, with most deaths from thirst and hunger, children included. Heirs did not inherit yet: of the rulers who died, most had an adult heir who was still unarmed.

With conception as a chance and pregnancy costing food, over 6 seeds and 3 hours the worlds split in two. In three the population fell to between 3 and 7, through fights and hunger, as it did before births. In one it held at about 22. In two farming took off: wheat went from 53 plants to 523 in 2 hours 30 minutes, with 170 loaves in the stores, and the population followed, to 178 and 310 at 3 hours. For now both are accepted: a society may fail, and with food to spare it grows until land or water run short.

The world is drawn at the sprites' native size and scaled up by an integer zoom, without interpolation.

The simulation advances in fixed steps of 0.1 seconds, however fast the frames come: a seed tells the same story on any machine and at any frame rate. Everything that happens is recorded as an event, with its time, its kind and the ids of who and what took part: trades, sales on credit, collections, defaults, broken rules, thefts, claims, fights, changes of owner, armed guards, pregnancies, births, deaths, inheritances and the founding of the institutions and of the bread monopoly. The HUD counts, measurements and tests read the events, and a history of the world can be told from them. The code is in `src/simulation/world/events.py`.

The history is told from the events in short sentences, each with its time, in a column on the right that H opens and closes; with it open, the mouse wheel scrolls it. Every change to how society is ordered is told: claims, challenges, changes of owner, inheritances and unions of land, workers bought or taken, the bread monopoly, the institutions, defaults, the deaths of rulers, the stores built, and every pregnancy and birth with both parents. Ordinary events are told only the first time: the first trade, sale on credit, collection, worker, debtor put to work, rule broken, worker caught, secret trade, theft, armed guard, arms bought and death. Humans are named by role and number, such as "ruler #2", with no proper names; a territory now produces several resources, so rulers are not named by them; each number takes the color of the territory the human belonged to when the line was told, as its ruler or a worker, and a free human's stays white. Over 8 seeds and 60 minutes, the history had 18 to 39 lines, against 34 to 767 events. The code is in `src/simulation/world/history.py` and `src/interface/history_panel.py`.

Only the seed, the living humans and the territories stay at the top of the screen, and the time gone by at its top right, with Paused beside it while the world is paused. Everything else the earlier sections say the HUD shows is in the info panel, a column on the left that I opens and closes, in sections: World (zoom, rain, workers, trades, births), Prices, Society, Disobedience and Credit. What lies under the mouse, a resource, a territory with its store and accounts, or a human, is described in a box beside the cursor, shown only when there is something besides bare ground, in titled blocks: the tile, its resource, its territory (what it produces, store, accounts) and each human (family, rank, activity, needs, what it carries, strength, ambition and hardship), one fact per row, with humans' numbers in their territory's color. The code is in `src/interface/hud.py` and `src/interface/info_panel.py`. A left click on a living human focuses on it, outlined in white instead of its territory's color; only clicking it again, or another human, takes the focus off it. One human is in focus at a time, and the camera does not follow it. Behind a tree, wheat or a building, its outline is still drawn over them, white, without its spear.

### Buildings

A store starts as the flag at the territory's center. Its ruler and workers bring wood for its building, gathered wherever they may gather it for the ruler and carried to the flag, as everything gathered for a store is carried to its door; a ruler also leaves there the wood it carries beyond the 2 it pays with. Workers bring wood before anything else, and a ruler after restocking. At 20 wood the store is built on the free site nearest the center, inside the territory: 2x2 tiles and a door below them, all walkable and with nothing on them, no grave and no other building. The two lower tiles block the way and the two upper ones can be walked through; the store is used at the door, the tile below its left half, and the flag stands on its roof. Nothing is planted or grows on its tiles. Until it is built, the store keeps only 20 units of what is gathered for it: the ruler and its workers stop gathering for it when it is full, but payments, collections and goods taken back from thieves still go in. Built, it has no limit. It passes with the territory to a new ruler and falls when the territory ends; the building of a land joined by inheritance falls too, its store going into the first.

A store keeps anything. Besides its own resource, a ruler at home leaves in it whatever else it carries beyond its reserve and the 2 units of each good it pays with, keeping only its spear, its fertilizer and, while another rules wheat, the wheat it plants; workers keep what they carry. A ruler at home who cannot pay from what it carries takes the payment from its store there and then, counting what it carries and what the store keeps together, and what it takes is set aside: not left again as surplus until it decides on something other than buying. With workers to keep and no food, or no water, in the store, the ruler and its workers gather what is missing for it wherever they may gather for the ruler, before their own resource. Over 16 seeds and an hour each: 256 alive at the end instead of 246, 134 births instead of 129 and 70 deaths instead of 75; 2865 trades instead of 1724 and 10638 goods in the stores instead of 8415; the institution founded in 10 worlds instead of 3 and built in 4 instead of 2. On the lake, 10 humans are alive at two hours instead of 9.

What a human carried when it died, its own goods and those it carried for a store, stays in its grave and can be taken out, in 1 second, by anyone who knows of it: a grave is seen like any tile, and one out of sight is remembered with what it held when last seen. The land's rules apply as to gathering there: on free land anyone takes, inside a territory its ruler and workers, and anyone else only by stealing. A human in need takes food or water from a grave it reaches in time, the best food first, before gathering; a ruler or worker gathering for a store takes from the graves in its land what the store needs, before gathering, and carries it to the door. Wheat that uses a grave up uses up what was left in it too. Over 16 seeds and an hour each, 100 takings and 195 units; 246 alive at the end instead of 224, 129 births instead of 106 and 75 deaths instead of 74. On the lake, 9 humans are alive at two hours instead of 11.

What a ruler or a worker gathers for a store is carried to its door, the flag before the building and the door after, apart from their own goods but in the same 10 units of the hands: while they carry it, their own goods have that much less room, and they neither eat nor sell it. They take it there once the hands are full, or once they have what the building still needs or what an unbuilt store still keeps, or when there is nothing more to gather; with full hands it goes first, before any need. A debtor's work pays its debt when it is delivered. What is carried is lost if the territory ends, or with its carrier's death.

Over 16 seeds and an hour each, against gathering that reached the store at once: 89 stores built instead of 95, the first after 551 seconds instead of 416 (median), 8572 goods in the stores at the end instead of 23352, 1684 trades instead of 1918, 31 conflicts instead of 44 and 12 lands taken instead of 23; the institution was founded in 5 worlds instead of 4 and built in 4 instead of 3. Births, deaths and the living stayed near (120, 80 and 232 against 125, 83 and 234).

Over 8 seeds and 60 minutes, every territory but 4 was built, the first between 205 and 409 seconds. Trades fell from 1810 to 818, survivors from 174 to 153, workers from 55 to 38 and births from 114 to 85; the institution was founded in 3 worlds, as before. Without the limit, trades were 856, survivors 176 and workers 59; without blocked tiles, trades were 779. The limit costs survivors and workers; what costs trades is not yet known, most likely the time spent bringing wood. In one seed free humans lived the whole hour on free wheat and water and their own bread, and never bought anything. The building is drawn in code until it has a sprite of its own, `assets/sprites/objects/store.png`. The code is in `src/simulation/humanity/territory/buildings.py`.

The game opens on a main menu, white with black text like the observer, with Continue, New game, Create a custom map, Settings and Quit, chosen with the mouse or with the arrows and Enter; Esc goes back. Continue lists the saved games, the latest first, each with its map or seed, its world's time and when it was saved. New game has two parts: a seed, typed in or left empty for a random one, and the maps, those that come with the game and the player's own. Create a custom map starts the editor on a map of grass, on the map of a typed seed or on a map. In a game, Esc opens the pause menu, with the world stopped behind it: Resume, Decoration mode, Save game, Settings, Main menu and Quit. Settings, from either menu, has the screen (a window or full screen at the display's own size), the window's size (960 × 640, 1280 × 720, 1600 × 900 or 1920 × 1080), the volume, the effects' volume, the music on or off and its volume, the volumes from 0 to 100% by 10%, and the language (English, Português or Español), changed with the left and right arrows or a click and kept at once in `settings.json` in the player's folder. The language changes every text at once, the history already told included: a line of the history keeps what it says, not its words, and is written in the language it is shown in. The texts are written in English in the code; `src/locales/pt.json` and `src/locales/es.json` translate each one, and a test checks that every text the code shows has a translation in both, with the same blanks. A text about a woman can have a feminine form, kept under the English text followed by `|female`: "a governante #1", "trabalhadora", "morta", "la gobernante". "Humano" stays, as the name of the species. A blank that brings an article next to a preposition is joined as the language joins them ("de o governante" becomes "do governante", "a el gobernante" becomes "al gobernante"). The Portuguese and Spanish texts were written with AI and still need a reading by someone who speaks them. A saved game keeps the version of the game's state it was written from; one from another version is listed as such and does not open. So that a version is never forgotten, `scripts/save_shape.py` records the shape of what a save holds, the attributes of each class and the members of each enumeration reached from a world and its history, under each version, and a test fails while the shape and the record of the current version differ.

Every sound is made in code, like old games, from square, triangle and sine waves and noise, at 22050 samples a second. The menus beep when the selection moves, when something is chosen and when Esc goes back. In a world, a milestone is heard when the human it is about is on screen: a birth (by its mother), a death, a claim, a conflict (by its challenger), a change of owner (by the new one) and a building (by its ruler); and so is a human on screen starting to gather wheat, wood, stone, water or a flower, at most one every 0.15 s. The wind blows in a world and the rain is heard while it rains; both stop while the world is paused, with Space or the pause menu, and the music goes on. The menus and the editor play a fixed track, four chords of C, A minor, F and G at 72 beats a minute; a world plays a calm, slow music composed from its seed, phrase after phrase, in a major or minor pentatonic scale, a root and a tempo from 54 to 68 beats a minute chosen by the seed, with draws of its own that never touch the world's. Its music goes on behind the pause menu. Without a sound device the game runs silent. The code is in `src/audio/`. A saved game holds the whole state of the world and its history, so it continues exactly where it was left and tells the same story. Saved games and custom maps are kept in the player's own folder (`%APPDATA%\humanity-simulator` on Windows, `~/Library/Application Support/humanity-simulator` on macOS, `~/.local/share/humanity-simulator` on Linux), 10 of each at most: with 10 kept, a new one waits for the player to save over one or delete one. Delete, pressed twice, deletes a saved game or a custom map; Enter, pressed twice, saves over a game. A saved game is written with pickle, which runs code when it is opened, so a save made by someone else should not be opened; a save from another version of the game is listed but does not open. The code is in `src/storage.py` and `src/interface/menu.py`.

A map is a scenario: a JSON file, in `scenarios/` for those that come with the game and in the player's folder for those made in the editor. It holds the whole map, the terrain of every tile, every resource and every human with its sex, ambition, strength, hunger and thirst, and the seed the draws come from while it runs, so a scenario tells the same story every time. A scenario changes the map, never the rules. The top of the screen shows the seed and the scenario's name.

A map of grass gets a random seed for its draws. Number keys pick the tool: 1 grass, 2 dirt, 3 water, 4 tree, 5 stone, 6 green wheat, 7 ripe wheat, 8 flower, 9 human, 0 eraser. Left click paints or places, dragging; right click erases, the humans on a tile first and then its resource; B widens the brush from 1 tile to 3 and 5. Water takes away what stands on it, and nothing is placed on water. Trees, stones and flowers are placed grown. A click with the human tool on an empty tile places a human, its attributes drawn as when a seed places humans; on a human it selects it, and then X changes its sex, J and K lower and raise its ambition and N and M its strength, by 0.05, T gives it a display name and Delete removes it. Humans are numbered in the order they were placed. A display name, of letters, digits, # and -, up to 12, unique on the map, is shown instead of the number in the history, beside the mouse and in the editor; with none, the number is shown. Taking a human away numbers again only those shown by their number, skipping the numbers that display names such as #12 already show, and one born later takes the next number above all of them. Ctrl+S saves the map under a name with a letter in it, and it appears in New game; a map that comes with the game is saved as one of the player's own; Enter plays it as it would be saved, and Esc goes back to the main menu. A map started from a seed keeps the seed and how many humans it placed, and its draws pick up where the seed's own world left them: saved unchanged, it tells the seed's own story. The game comes with one map, `lake`: the stretch of seed 966467917 where #1, #2, #3, #5, #11 and #12 lived in version 1.1.1, at 7:30: the 32 × 32 tiles from (0, 28), the clearing of wheat and stones and the lake below it, set in the middle of an 80 × 60 map of grass. The six are shown by their numbers of then, as display names, and keep their attributes, needs and goods of that moment, #12 grown and the daughter of #3 and #2, and #1 is armed and rules her land of 10 × 10 tiles in the same place; the first to be born there is #13. Its store starts unbuilt and empty, and the story it tells from there follows the rules of now. A map can keep, besides the attributes of each human, its number, its display name, its parents and its goods, and the territories it starts with; parents and land follow their humans when the editor numbers them again. The code is in `src/simulation/world/scenario.py` and `src/interface/editor.py`.

| Control | Action |
| --- | --- |
| WASD or arrows | Move the observer (Shift speeds up). |
| Mouse wheel, `+` and `-` | Zoom. |
| Space | Pause the simulation; the observer keeps moving. |
| R | Toggle rain (visual only). Rain also comes by itself: after 10 to 20 minutes of the world's time without it, drawn, it rains for 2 to 5, drawn too, from the world's seed apart from the story's draws, so a seed rains at the same times. Turned on with R, it falls as long as a drawn rain; turned off, it holds off until the rain falling ends, and the next comes when drawn. A saved game keeps the times of its rains, not a toggle. |
| Tab | Decoration mode, also in the pause menu: the whole world fills the screen, without the panels, the clock, the observer or the mouse, scaled by the largest whole factor that fits, or by a fraction below 1 when the world is larger than the screen; with no one left alive for 5 seconds, another world starts from a random seed. Tab or Esc leaves it; Space still pauses. |
| Esc | Open the pause menu. |

> The Christmas miracle is not to turn the world into a paradise, but to turn its people into people able to live in it without making it a hell.

On 25 December, by the player's computer's date, snow falls instead of rain, at the same times and with the same darkening, silent, and the world takes the Christmas mindset for the day. How humans weigh their choices lives in `src/simulation/mindsets/`: before weighing a choice the code asks a question by name, and the answer comes from the first mindset that has one, in this order: the human's own, if it has one; the mindset of the day, the world's; and the default, in `default.py`, which answers every question. A mindset answers only what it changes, so `christmas.py` holds only the day's differences: nobody turns on its ruler, breaks its rules or so much as weighs it; nobody uses force, so there are no challenges for land, no workers taken by force (they are paid for) and no debts collected by force; every human walks at the pace of the children it raises, waiting up to 10 seconds at a time for one more than 2 tiles away, counts them in its trip check and lets them eat and drink first, and goes back with what a child lacks when one more than 2 tiles away is hungry or thirsty, at 50 or below; workers, like rulers, leave their surplus in the store they serve; anyone who sees anyone short of food or water it carries beyond its reserve goes and gives them a unit, once per need, with a chance of 1 minus its ambition; each keeps to one lover, the other parent of its eldest child alive, and has a child by no one else while that one lives; there is no child between close kin: one descended from the other at any depth, siblings or half siblings, aunt or uncle and niece or nephew, or whoever raised a child and that child; there is no bread monopoly: the rulers do not start it, and one already begun holds off for the day, so stores sell wheat again and nobody bakes for them, until it holds again the day after; and graves are left alone while there is another way: wheat is planted off them, on a grave only when the planter knows no other tile of its land to plant, and without fertilizer, and what lies in them is taken only when nothing else the human knows provides. A choice ruled out is not drawn and refused: it is never weighed, so a pair is drawn for conception only if both their mindsets allow it, and a ruler does not weigh force to take a worker. A world playing at midnight changes mindset as the date changes. Snow falls as `assets/sprites/effects/snow.png` shows it. `HUMANITY_SIMULATOR_CHRISTMAS=1` makes any day Christmas, to try it.

Over 16 seeds and an hour each, Christmas against any other day: 259 alive at the end instead of 256, 88 births instead of 134 and 21 deaths instead of 70; no conflicts and no lands taken, against 34 and 17; 2904 trades instead of 2865 and 17261 goods in the stores instead of 10638; the institution founded in 9 worlds instead of 10 and built in 2 instead of 4; nothing taken from graves, against 91 takings. In seeds 1 to 4, 4 to 11 gifts a world; when only kin gave, 0 or 1. On the lake nobody dies in two hours: #13 is born to #12 and #11 at 1:08, and #14 to #3 and #2 at 1:32. Before stores kept the workers' food and water, hunger killed three in the second hour: all the ripe wheat lies on #1's land, and #3's store kept only wood.

When a grown human decides, it weighs these in order, and the first it sets out on is what it does; they are listed, each with its name, as `DECISIONS` in `src/simulation/agents/human.py`, so a new rule goes in at a place that can be seen: accept an offer of work; with its hands full and a store's goods among them, carry them to the store; provide for an urgent need; keep its reserve of food and water; on Christmas, go back to a hungry or thirsty child; give to someone in need; defy its ruler; rise as a guard; escort its ruler; collect a debt; arm a guard; bake bread for its store; carry a load to its store once it is enough; work for its ruler; raise the institution; gather the food or water its store lacks; restock its store; build its store; carry whatever it has for the store; plant wheat; make bread; pursue its ambition. With none, it wanders. A child only follows whoever raises it.

To see what a change does, `scripts/measure.py` measures the simulation without changing it: `worlds` runs seeds 1 to 16 for an hour each, 4 at a time, and prints the totals and how each spreads between seeds, its lowest, middle and highest value and how many seeds had none, and the deaths by cause, children apart from grown humans, read from the dead: of thirst or hunger when it ran out, otherwise in a conflict (`--seeds` for more seeds, `--christmas` on Christmas, `--save` to keep them); `story` prints the lake's two hours as the history panel tells them; `fingerprint` hashes the first 30 minutes of seed 966467917's story, the same as long as no story changes; `activities` prints how the grown humans spent the hour, each goal as a share of their time, walking to it apart from doing it; `compare` puts saved measurements side by side. `reference` writes all of it to `scripts/reference/`, and `check` measures again and prints what differs from it, the shares of time included: a change meant to leave the stories alone should print nothing but "unchanged", and a change meant to alter them writes a new reference in the same commit.

## 10. First prototype scope

- [x] Render the map and the existing sprites.
- [x] Implement the camera and/or the observer's movement.
- [x] Distribute resources on the map.
- [x] Create autonomous humans with movement, hunger and thirst.
- [x] Implement gathering, inventories and resource growth.
- [x] Implement spear making and bread production.
- [x] Implement territory claims and transfers.
- [x] Implement barter and prices initially set by force.
- [x] Implement labor in exchange for protection.
- [x] Implement the economic institution once there are four rulers.
- [x] Allow actions that break social rules, and changes of ownership.

## 11. Open decisions

- Distribution of resources and whether they replenish; finite stone, water renewed by the weather and weapon durability are suggestions not yet confirmed.
- Influence of rain on the economy and on farming.
- Negotiation, and recognition of territories beyond automatic.
- Human behavior, worker compensation and the conditions for joining a ruler.
- The game's name and final interface details.
- Political systems and other institutions, reserved for later stages.

## Core principle

Civilization is not the starting point of the simulation. It is the result of the relations between individuals, resources, needs, power and social rules that develop within the world.

Trust and loyalty are not feelings in the simulation: they are calculations of power and interest. A debt is honored where the creditor can enforce it; a worker obeys while obeying pays more than rebelling.

The humans in the simulation have needs, ambition, strength and nothing else. With that they arrive at trades, rules, obedience and institutions: a society that works. What it lacks is left for the player to notice.

That is why the player does not intervene. It is the only consciousness on the map, and its role is to observe.

## Decision log

| Date | Decision |
| --- | --- |
| 2026-12-20 | Python with pygame-ce, like the other projects. |
| 2026-12-20 | 80 × 60 tile world generated from a seed, with resources in clusters. |
| 2026-12-20 | Trees with 6 growth stages and wheat with 3, matching the sprites. |
| 2026-12-20 | Rain is visual only until its influence on the economy is decided. |
| 2026-12-21 | Humans drawn as rectangles until `human.png` exists. |
| 2026-12-21 | Satiety and hydration go from 100 (full) to 0 (death). |
| 2026-12-21 | Raw wheat stays edible, as in real life. |
| 2026-12-21 | Bread restores 50 satiety and raw wheat 30, since the raw grain is poorly digestible. Bread takes 1 wheat and 1 water. |
| 2026-12-21 | A spear takes 1 stone and 1 wood. |
| 2026-12-21 | Ambition, a trait from 0 to 1, decides who seeks power; anyone can. |
| 2026-12-21 | Claims are 10 × 10 squares around a free source, for the resource with the fewest rulers (stone, wood, wheat, water on a tie). |
| 2026-12-21 | Armed rulers recognize each other's territories automatically, until conflict rules exist. A territory ends with its ruler. |
| 2026-12-21 | Ruled resources are worth 5 and free ones 1, for everyone; products are worth their inputs. |
| 2026-12-21 | Each territory has an unlimited store at its center: the ruler stocks it and buyers pay into it. |
| 2026-12-21 | Buyers pay with the least overpayment and get no change; food is never paid with food, nor water with water. |
| 2026-12-21 | Only an urgent need with no other way out leads the unarmed to work for a ruler. Protection, for now, is access to the territory and the store. |
| 2026-12-21 | Workers gather for the ruler's store and take from it only their reserve. They do not seek power while employed. |
| 2026-12-21 | Territories grow: a ruler may claim, in person, another 10 × 10 square around a free source of its own resource. |
| 2026-12-21 | A ruler keeps 20 units in the store, and goes home for goods when it has nothing to pay with. |
| 2026-12-21 | The bread monopoly begins only after a human from another territory uses wheat to plant; from then on, everyone trades bread in place of their own wheat. |
| 2026-12-21 | Stone is finite (8 units per stone); water never runs out; trees and wheat regrow after harvest. |
| 2026-12-21 | A human carries up to 10 units and keeps a reserve of 2 water and 2 wheat. |
| 2026-12-21 | The economic institution is founded when all four raw resources have rulers, and it outlives its founders. |
| 2026-12-21 | Scarcity price: units existing in stores and inventories; the most abundant costs 1, the others the most abundant count divided by their own. |
| 2026-12-21 | Under the institution, bread and the spear cost the sum of their inputs. |
| 2026-12-21 | Under the institution, workers cannot buy stone or wood. |
| 2026-12-21 | Under the institution, a ruler stocks 20 times the price of their resource, up to 200. |
| 2026-12-21 | A claim or growth takes place only if its whole 10 × 10 square holds no one else's land, since that would mean armed conflict. |
| 2026-12-21 | A ruler grows next to their own land first, by the largest rectangle that fits; a separate piece takes a whole free square. |
| 2026-12-21 | Rulers offer keep (food and water from their store) for work; an unarmed human accepts once half of their recent time goes to paying to survive. |
| 2026-12-21 | Rulers of other resources plant wheat in their own territory (up to 4 plants, graves first); the first such planting starts the bread monopoly. |
| 2026-12-21 | Under the monopoly wheat leaves trade, and each ruler and their workers bake the store's wheat into bread. |
| 2026-12-21 | Scarcity counts each bread as its wheat and water. |
| 2026-12-21 | The monopoly binds rulers and their workers; free humans still pay with wheat. |
| 2026-12-21 | Under the monopoly, free humans may pay for bread with wheat. |
| 2026-12-21 | Rivals with no wheat of their own and none free buy seeds from free humans, from their wheat beyond the food reserve. |
| 2026-12-21 | A free seller gives wheat from their food reserve only for a food that feeds more than wheat. |
| 2026-12-21 | Workers may become defiant (3% times ambition plus hardship per decision): they hide stone and wood, gather for themselves, trade in secret and arm themselves. A ruler who sees it within 5 tiles confiscates their stone and wood and sends them away. |
| 2026-12-21 | An armed worker turns on its ruler; an armed human with no free land challenges the nearest ruler of what it needs most. |
| 2026-12-21 | Fights are won with a chance equal to one's share of the strength (spear plus armed supporters); the loser dies, and a winning challenger takes the whole territory. |
| 2026-12-21 | Trust and loyalty are modeled only as power and interest, never as feelings, memory or reputation. |
| 2026-12-21 | The player does not intervene: it is the only consciousness on the map, and noticing what the simulated society lacks is up to it. |
| 2026-12-21 | Strength is individual (inborn, doubled by a spear, lowered by hunger and thirst); fights are duels in sequence, and anyone near takes the side that gives them the most expected gain. |
| 2026-12-21 | Rulers arm guards only while they would beat all of them together; guards escort, keep watch, fight by interest and may turn on their ruler. |
| 2026-12-21 | Stores sell on credit to whom the ruler or its guards would beat (a guard, only if the ruler would): the buyer pays what it has and owes the rest, overpaying leaves credit, and a debt due after 180 seconds is collected by taking what the debtor carries and the rest in work. Accounts belong to the store. |
| 2026-12-21 | At the first default the economic institution also takes over credit: one account per human valid at every store, and no one owes more than a worker would pay until the debt falls due. No interest for now. |
| 2026-12-22 | A defiant worker that cannot gather what its ruler does not produce trades with a defiant worker of another ruler, buys in secret from another store or, last, steals from another ruler's land, whose owner or guards may take it back. Only making a spear turns a worker on its ruler. |
| 2026-12-22 | Rulers of other resources plant wheat with no limit but what they can spare (beyond their reserve and their store's stock target), and their workers harvest it into the store. |
| 2026-12-22 | Humans are born of a female and a male, grow up following their mother and take her position. A ruler's heir is its eldest son, or eldest daughter with no son; the ruler employs the heir's mother to raise it, arms the grown heir first, and the territory passes to the heir only if adult and armed. |
| 2026-12-22 | A ruler that cannot gather the stone or wood for its heir's spear buys it, or a spear ready made, which stores sell only to rulers. |
| 2026-12-22 | The simulation advances in fixed steps of 0.1 seconds, so a seed tells the same story at any frame rate, and what happens is recorded as events, from which the counts are read. |
| 2026-12-22 | The game opens on a start menu where the seed is chosen. |
| 2026-12-22 | Conception is a chance while a well-fed pair stays near, and a pregnant female gets hungry and thirsty faster. |
| 2026-12-22 | A ruler acquires the labor of its heir's mother from another ruler by force if stronger, and otherwise pays what her work would yield. |
| 2026-12-22 | Two rulers with the same heir are allies while it lives: they leave it where it is, defend each other, sell to each other on credit and the heir may inherit both lands. |
| 2026-12-22 | An heir that inherits a second land unifies it with the first: one territory, both resources, one store. A territory may produce more than one resource. |
| 2026-12-22 | A territory produces every resource with a source inside it; only those claimed or inherited count as ruled. |
| 2026-12-22 | Flowers spread up to their starting number; two make a fertilizer, which speeds wheat 1.5 times until the harvest. |
| 2026-12-22 | No cap on flowers: they spread once a minute, and picking keeps them down; fertilizer lies under its wheat. |
| 2026-12-22 | Territory, economy and institutions moved into `simulation/humanity/`. |
| 2026-12-22 | The economic institution is founded by the rulers who gain a share of wealth from prices by scarcity, once they are stronger than those who lose. |
| 2026-12-22 | The institution needs a balance of power: at least 3 rulers, a purchase between rulers, and no ruler able to beat all the others. |
| 2026-12-22 | The institution needs a ruler to have lost 40 buying from other rulers at prices by force, instead of a single purchase. |
| 2026-12-22 | Rulers whose heirs are of one line, one the parent of the other, are allies too. |
| 2026-12-22 | A history panel (H) tells every change to how society is ordered and the first time of each ordinary event. |
| 2026-12-22 | In the history, a human's number takes the color of the territory it belonged to at that moment. |
| 2026-12-22 | The history names rulers by number; the bread monopoly names the rulers who claimed the wheat. |
| 2026-12-22 | The top of the screen keeps only the seed, the living and the territories; the rest moves to an info panel (I), and the tile under the mouse to a box beside it. |
| 2026-12-22 | The box by the mouse is set out in titled blocks, one fact per row. |
| 2026-12-22 | A store is built with 20 wood, on 2x2 tiles with a door below; until then it keeps only 20 units of what is gathered for it. |
| 2026-12-22 | The history tells every pregnancy and birth; the mouse box keeps the parents of those born in the world. |
| 2026-12-22 | A click focuses on a human, outlined in white. |
| 2026-12-22 | Only clicking the human in focus again, or another human, takes the focus off it. |
| 2026-12-22 | Mating stays without pair bonds: any fed male nearby may be the father. Pair bonds and paternity chosen by interest may come later, as an institution. |
| 2026-12-22 | Among the males near, the father is drawn in proportion to strength times ambition. |
| 2026-12-22 | The institution is built with 45 wood, split among its founders by what they gain; prices come from scarcity only once it is built. |
| 2026-12-22 | With no worker or guard its store can keep, a founder carries its own part of the institution's wood. |
| 2026-12-22 | A female with ambition below 0.5 mates with the first male nearby; from 0.5 up, the father is drawn by strength times ambition. |
| 2026-12-22 | Conception has no inbreeding rule yet. |
| 2026-12-22 | Between kin, and whoever raised a child, conception is not drawn for 100 s after the younger grows up; a child of kin may be born weaker, so rulers with no heir refuse kin and others refuse now and then. |
| 2026-12-23 | Siblings and half siblings count as kin. |
| 2026-12-23 | A worker who accepted keep does not resent the first shortage of its ruler's store: until the store keeps it again, paying adds no hardship. |
| 2026-12-23 | With all the wheat it may gather still green, a human waits beside the nearest plant if it ripens before the nearest store selling food could be reached. |
| 2026-12-23 | Only a hungry human waits for green wheat, not one filling its reserve. |
| 2026-12-23 | Scenarios: a seed with changes to its map, chosen by name in the menu; they change the map, never the rules. |
| 2026-12-23 | The store has its own sprite with the flag on its roof; pure white in a sprite is reserved for the territory's color, and the separate flag marks only stores not built yet. |
| 2026-12-23 | The institution's building has two sprites, market and bank; the bank replaces the market once the institution takes over credit. |
| 2026-12-24 | Each of a pair refuses conception with a chance equal to its hardship; nothing is drawn without hardship. |
| 2026-12-24 | Setting out for a new place, a human checks that its other need lasts the way, and gets it first if not. |
| 2026-12-24 | Humans know only what they see, in a rectangle 40 tiles ahead, 20 aside and 10 behind, and what they remember; in need they explore when they know no source they would reach. |
| 2026-12-24 | A human takes food or water from a store only if it reaches it before the need runs out, and goes for any source only if the need also lasts the time to gather and one second more. |
| 2026-12-24 | A pregnant guard who decides to turn on its ruler waits for the child to be born, while it still guards that ruler. |
| 2026-12-26 | A map editor makes the scenarios, which now hold the whole map: terrain, resources and humans with their attributes. |
| 2026-12-26 | A main menu with Play, Create a custom map and Quit; Play lists a seed apart from the saved maps. |
| 2026-12-26 | Saved games: Continue and New game in the main menu, a pause menu on Esc; 10 saved games and 10 custom maps at most, kept in the player's folder. |
| 2026-12-26 | Settings: the screen, the window's size, three volumes and the language, in the main and pause menus. |
| 2026-12-26 | Sound made in code: menu beeps, milestones and work of the humans on screen, wind and rain, a fixed track for the menus and music composed from each world's seed. |
| 2026-12-26 | Languages: English, Portuguese and Spanish for every text, the history included, changed in Settings. Saves from before are another version. |
| 2026-12-26 | The wind and the rain stop while the world is paused with Space; the music goes on. |
| 2026-12-26 | The `lake` map: the stretch of seed 966467917 where #1, #2, #3, #5, #11 and #12 lived in version 1.1.1. Maps keep numbers, parents, goods and territories. |
| 2026-12-26 | Display names, given in the editor with T and shown instead of the number. `stones-east` is no longer in the game. |
| 2026-12-26 | Feminine forms in Portuguese and Spanish for texts about a woman: the ruler, the worker, dead, heir, defiant. |
| 2026-12-27 | The time gone by at the top right of the screen, with Paused beside it; it leaves the info panel. |
| 2026-12-27 | `male.png`: grown men are drawn with their sprite, walking in two steps, outlined in their territory's color. |
| 2026-12-27 | The man's sprite moves to `characters/human/`; its shirt takes the territory's color, its outline only the focus, and its skin and hair the human's tones, drawn and inherited. |
| 2026-12-27 | The outline of the human in focus is drawn over whatever covers it. |
| 2026-12-27 | `female.png`: grown women are drawn with their sprite, as men are. |
| 2026-12-27 | `pregnant_female.png`: a pregnant woman is drawn with it until the birth. |
| 2026-12-27 | The spear held to the side passes through the sprite's hand, 5 pixels closer to the body. |
| 2026-12-27 | The spear held straight up stands in the hand, behind the body when turned away and covered by what stands in front. |
| 2026-12-27 | Human sprites split into `adult/` (with `female/` holding `female.png` and `pregnant.png`) and `child/`; boys are drawn with `child/male.png`, and the adults' back steps start with the other leg. |
| 2026-12-27 | `child/female.png`: girls are drawn with their sprite; every human now has one. |
| 2026-12-27 | `wood_pile.png`: the wood of a store being built shows at its flag, and the institution's pile takes the sprite, each growing by quarters of the cost. |
| 2026-12-27 | Graves are drawn with the ground: a human stepping onto one walks over it. |
| 2026-12-27 | Behind what covers it, the human in focus shows its sprite's whole outline, thick corners and the line between the legs included, not only the silhouette's edge. |
| 2026-12-27 | `player.png` is renamed `observer.png`, the name the code gives it. |
| 2026-12-27 | The world darkens by 20% while it rains, fading in and out over 3 seconds. |
| 2026-12-27 | Rain comes by itself, from the seed: every 10 to 20 minutes, for 2 to 5; R still toggles it. |
| 2026-12-27 | An heir, a child too, wears the color of the land it is to inherit. |
| 2026-12-27 | What is gathered for a store is carried to its door, in the same 10 units of the hands as the carrier's own goods. |
| 2026-12-27 | A ruler takes someone other than its first lover only if it would beat that lover armed; a father waits for the birth of its child before turning on its ruler. |
| 2026-12-27 | When a first lover dies, the next takes its place. |
| 2026-12-27 | A dead first lover's place passes at once to the other parent of the next child. |
| 2026-12-27 | Christmas: on 25 December snow falls instead of rain and the world runs by gentler rules, kept in their own file. |
| 2026-12-27 | Christmas: one lover each and no child between close kin; a barred choice is never weighed. |
| 2026-12-27 | Christmas: no bread monopoly; one already begun holds off for the day. |
| 2026-12-27 | Christmas becomes a mindset: each question is answered by the human's own mindset, then the day's, then the default; on Christmas anyone gives to anyone, and wheat is planted without fertilizer and on a grave only when no other tile is known. |
| 2026-12-27 | What the dead carried stays in their grave, to be taken by the land's rules: for needs and for the store first, and on Christmas only when there is no other way. |
| 2026-12-27 | A store keeps anything: rulers leave any surplus there, set aside what they take to pay with, and with workers gather the food or water it lacks; on Christmas workers leave their surplus too. |
| 2026-12-27 | Decoration mode, on Tab or in the pause menu: the whole world alone, and a new one when it is left empty. |
| 2026-12-27 | The N key no longer makes a new world during a game; a new game starts from the main menu. |
| 2026-12-27 | Right- and left-handed humans: the spear is held in the human's own hand, behind the body when that hand is on the far side; half the first humans are left-handed, and children inherit it like their tones. |
| 2026-12-27 | Rulers plant only where they saw empty ground, as far as they remember. |
| 2026-12-27 | The rain falls as streaks made from the water's sheet, under the splashes, and the snow as single white pixels, from the same sheet. |
| 2026-12-27 | `scripts/measure.py` measures the simulation and checks it against a reference kept in `scripts/reference/`. |
| 2026-12-28 | A test keeps the saves' version in step with the shape of what they hold. |
| 2026-12-28 | The measurement tool reports the share of time spent on each goal, and the reference keeps it. |
| 2026-12-28 | The order in which a human decides is a named list of steps, `DECISIONS`, with the same order as before. |
| 2026-12-28 | The measurement tool shows how each count spreads between seeds. |
| 2026-12-28 | The market's sprite replaces the building drawn in code; the bank shows it too until its own sprite exists. |
| 2026-12-28 | `scripts/test.py` runs the tests a file per processor at a time, in half the time; the CI runs them so too. |
| 2026-12-28 | Tried and turned down: a human who came for wheat from beyond 10 tiles and found it harvested waited there for it to ripen. In 16 worlds of an hour it left 272 alive and 32 dead of hunger, against 322 and 12; waiting only when hungry, with no ripe wheat within 10 tiles and if the plant ripened before the nearest ripe wheat could be reached, it left 316 alive and 16 dead of hunger, against 337 and 14 without it. |
| 2026-12-28 | A free human whose food and water lie far from home leaves it, and makes its home where it was last well fed. |
| 2026-12-28 | The measurement tool counts deaths by cause. |
| 2026-12-28 | Anyone plants wheat where it farms when the plants it knows there are fewer than one for each one it feeds. |
| 2026-12-28 | A ruler owns every resource with a source in its land, and only there: what the lands produce is what is ruled. |
| 2026-12-29 | A human eats and drinks what it carries beyond its reserve until full, wasting what passes 100; on Christmas, only what fits. It keeps what pays a debt or a purchase, and the surplus to sell while it is dear; after the bread monopoly only the defiant keep wheat to sell. |
| 2026-12-29 | The reserve counts one more unit of food and water for each child raised, and on Christmas a raiser goes back to a hungry or thirsty child out of reach. On Christmas children who died went from 9 to 6; on an ordinary day 35 still die, 26 of thirst, most with their raiser out of reach: caring on any day is the open question. |
| 2026-12-29 | Tests that run a whole world run at least 20 minutes of it. |
| 2026-12-29 | A free human left without a home and then freed again from a ruler counts its time without one from then, and settles again; before, it never did. |
| 2026-12-31 | The market sprite is symmetric: the left post had its light and dark wood swapped on three rows. |
| 2026-12-31 | A published release gets the game built for Windows, macOS and Linux, a single executable zipped for each, attached by a workflow. |
| 2026-12-31 | A save that can't be read shows its notice only for the errors of reading a file: a broken one, one cut short or one from another version. Any other error is a bug and stops the game, instead of passing for a broken save. |
| 2026-12-31 | `python main.py <seed>` opens the world of that seed, without the menu, as the conventions' game template does. |
| 2026-12-31 | The project follows the conventions' game template: pygame-ce 2.5.9 and ruff pinned with their hashes, every public class and function documented, ruff in CI and the workflows' actions pinned by commit, with read-only permissions. The push trigger stays on every branch, so work pushed outside main is still tested. |
