# Gold Golem

<a href="https://fatlard1993.github.io/ender-index/mod/github/fatlard1993/gold-golem"><img src="https://fatlard1993.github.io/ender-index/badge.svg" alt="Get it on ender index"></a>

A golem built of gold, the way an iron one is built of iron. It does not fight for you: it keeps you alive. Every few seconds it mends whoever is hurt around it, paid for out of gilt that slowly comes back by itself and quickly with gold you feed it, and piglins near one leave you alone as if you were wearing gold yourself.

![A gold golem standing beside an iron golem, two thirds its height and gold from head to foot](screenshots/gold-golem-front.jpg)

## Why

The game has a golem that fights, a golem that throws snowballs and a golem that sorts chests. Nothing in it looks after anyone. This adds the one that does, out of the metal the game already ties to healing: golden apples, golden carrots, and the gold piglins will trade their tempers for.

## Building one

Exactly like an iron golem, in **blocks of gold**: two stacked, one more on each side of the top one, and a carved pumpkin or jack o'lantern on top, placed last. The blocks vanish and the golem stands where they were. A dispenser facing the spot can place the pumpkin, the same as for an iron golem.

That is four blocks of gold, thirty-six ingots. It is meant to be something you build once for a base or a village, not something you keep a stack of.

## What it does

- **It mends.** Every five seconds, everyone hurt within six blocks gets Regeneration II for six seconds: players, villagers and wandering traders, golems of every kind, and any animal someone has tamed. Never a monster.
- **Gilt pays for it**, one gilt per pulse. Gilt comes back by itself, one every two minutes; feed it gold nuggets or golden carrots to top it up faster. Right-click one with an empty hand to see how much it has left.
- **Piglins leave you alone** within sixteen blocks of one, as if you were wearing gold.
- **Its own body is repaired with gold ingots.** Put a lead on it to move it; it keeps to wherever you take the lead off.

## Learn more

- [Mending and gilt](docs/mending.md): who it mends and how far it walks to them, what gilt costs and what refills it, repairing it, moving it, and what it drops.
- [Piglins](docs/piglins.md): what a gold golem changes for piglins, and what it does not.
- [Its own animal, on the iron golem's bones](docs/body.md): what it takes from the iron golem and the copper golem, how it moves and sounds, and how a village sees it.
- [In Village Builder villages](docs/villages.md): what a village pays to build one, and how [Village Builder](https://github.com/fatlard1993/village-builder) counts it.

## For server owners

### Pandorical

[Fabric API](https://modrinth.com/mod/fabric-api) and [Pandorical](https://github.com/fatlard1993/pandorical) are required on the server, Pandorical at least the version this mod's `fabric.mod.json` names; the mod will not load without it. It is needed on every Java player's client too: the golem and its spawn egg are new to the game's registries, so a Java client without Pandorical is refused when it joins.

A Bedrock player let in through [Pandorical Geyser](https://github.com/fatlard1993/pandorical-geyser) sees an iron golem two thirds the size of the real ones, because the golem's size is the game's own scale attribute and every client reads that. It still mends them, still keeps piglins off them, and is still named Gold Golem wherever the game names it.

### Development

A gold golem is `gold-golem-justfatlard:gold_golem`, with its own goals, health, loot, name and body, and underneath it is the iron golem's own code.

Installing, the art and the tests are in [DEVELOPMENT.md](DEVELOPMENT.md).

### License

MIT, see [LICENSE](LICENSE).
