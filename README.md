# VentCrawler

**A 3D-printed robot that drives itself through a duct, films it, and brushes the lint loose.**

Its whole front end turns. Tilted wheels on it work like a screw thread, so one motor both spins the brush and pulls the robot along, while a camera looks ahead through a hollow rod in the middle.

![VentCrawler, its vacuum cuff and its control box](docs/images/robot.png)

> ## Bench prototype: not for real dryer vents
>
> **Use it only in a loose test duct on your bench.** A robot or a wad of lint left in a dryer vent can start a fire, or block a gas dryer's exhaust. Two parts need a redesign before anyone tries it in a wall:
>
> 1. **The front end can come off.** Only three screws hold it on, and nothing on the central rod would catch it.
> 2. **The rear arms can dig in on the way out**, so pulling harder may jam it tighter.
>
> Nobody has printed or run one yet. Until those are changed and tested, clean your vent with a brush kit or have a professional do it. If you'd like to solve them, [please do](CONTRIBUTING.md).

## What it does

- **Drives and brushes with one small motor**, up to 43 mm (1.7 in) a second
- **Shows live video** on your phone, with photos and a report
- **Moves only while you hold a button**, and stops if it loses the phone
- **Cuts the motor** when the current says it's jammed
- Trails a **steel pull rope** in its tether

[![VentCrawler in simulation](docs/images/simulation.gif)](docs/simulation.mp4)

*A simulated test duct, sped up. How well it really loosens lint is unknown. [Watch the full video](docs/simulation.mp4).*

## Try it without a robot

You need Python 3.9 or newer.

```bash
git clone https://github.com/pkowalik/ventcrawler.git
cd ventcrawler
pip install ./software
ventcrawler demo
```

## Build one

| Step | Guide |
|---|---|
| 1. Buy the parts, about $270 | [Parts list with store links](docs/PARTS.md) |
| 2. Print the parts, about 440 g of PETG | [Print settings](#print-settings) |
| 3. Put it together | [Assembly](docs/ASSEMBLY.md) |
| 4. Load the software and test the stops | [Setup](docs/SETUP.md) |

**Main components:** Raspberry Pi Zero 2 W, a Pololu 63:1 carbon-brush gearmotor, a DRV8871 motor driver, an INA219 current sensor, a 5.5 mm USB endoscope camera, a hollow M10 × 1 lamp rod, a nylon strip brush, a red stop button and a 30 W USB-C adapter. Store links for each are in the [parts list](docs/PARTS.md).

## Print settings

Use **PETG** with 0.2 mm layers. Everything fits a 210 × 210 mm bed, and STL files are already turned the right way up. Ready-made plates are in [`hardware/3mf`](hardware/3mf).

| File | Copies | Walls | Infill |
|---|---|---|---|
| `pod.stl`, `pod_cap.stl`, `ring_gear.stl` | 1 each | 5 | 60 % |
| `head.stl`, `pinion.stl` | 1 each | 6 | 100 % |
| `front_arm.stl`, `rear_arm.stl` | 3 each | 6 | 100 % |
| `wheel.stl` | 6 | 5 | 100 % |
| `wheel_spacer.stl` | 6 | 4 | 100 % |
| `spacer.stl` | 1 | 4 | 100 % |
| `brush_hub.stl`, `nose.stl` | 1 each | 4 | 40 % |
| `box.stl` | 1 | 3 | 25 % |
| `box_lid.stl` | 1 | 3 | 30 % |
| `cuff.stl` | 1 | 3 | 20 % |

STEP files for changing a part are in [`hardware/step`](hardware/step).

![VentCrawler in a cut-open test duct](docs/images/duct.png)

## Safety

- **Test duct only:** loose, smooth, rigid metal, up to 1.5 m (5 ft) long, with both ends open and in reach. Never a dryer vent, flue, chimney, or bathroom or kitchen exhaust.
- **The brush and gears can catch fingers, hair and sleeves.** Keep the red button pressed until your hands are clear.
- **Lint burns.** Its motor has brushes that spark, in a pod that's sealed with silicone but hasn't been tested. Use only a little dry lint, away from flames and dryers, and empty the vacuum outdoors.
- **Pull gently by the ring**, with no more than about 50 N (11 lb). If it won't come, take the test duct apart.
- Pull-test the front arms and the tether as the guide shows, and count its wheels, rings and brush strips after every run.
- Wear gloves and glasses. Duct edges and cut wire rope are sharp.
- Have someone qualified check the design and the wiring before you power it up.

## Limits

- 100 mm (4 in) smooth, rigid duct. Straight runs only. On paper it passes wide bends, but not sharp elbows.
- Light, dry lint. It backs away from clumps rather than clearing them.
- It can't measure how far in it is. The tether's marks do that.

## How it works

1. **The front wheels are tilted**, so when the head turns they trace a screw thread along the duct: 56 mm for each turn.
2. **The rear wheels are straight**, which stops the body from spinning.
3. **The motor's current shows the drag.** Above 0.6 A for half a second, the software cuts the power. The driver's own limit is about 1 A, and there's a fuse.
4. **It sweeps in short stretches**, then has to back up, so that lint doesn't pile up ahead of it.

## License

[Apache 2.0](LICENSE) for the code, the design files and the guides. You can build, change and sell it.
