# Software setup

**For a loose test duct only.** See [Safety](../README.md#safety).

## 1. Load the Raspberry Pi

1. Use Raspberry Pi Imager to write **Raspberry Pi OS Lite (64-bit)**. In its settings, set the name to `ventcrawler`, add your Wi-Fi and turn on SSH.
2. From your computer, run `ssh YOURNAME@ventcrawler.local`, using the user name you chose.
3. Turn on the sensor bus and install the software:

```bash
sudo raspi-config nonint do_i2c 0
sudo apt update
sudo apt install -y git python3-venv python3-opencv python3-gpiozero python3-smbus2
git clone https://github.com/pkowalik/ventcrawler.git
cd ventcrawler
python3 -m venv --system-site-packages .venv
. .venv/bin/activate
pip install --no-deps ./software
ventcrawler --version
```

## 2. Bench test

Hold the robot in a padded clamp, with nothing near the brush. Tie back long hair and wear glasses.

```bash
ventcrawler bench
```

- The head turns one way, then the other. It should draw well under 0.6 A.
- It then asks you to press the red button, and tells you if it noticed. **Don't go on until it does.**

Then run `ventcrawler start` and open the link it prints on your phone.

- Hold **Hold to look**. The head turns the way that would drive it in. If it's the other way, save `{"invert": true}` in `crawler.json`.
- Let go. It must stop at once.
- Hold the button and turn off the phone's Wi-Fi. It must stop within a second.
- Hold the button and hold the brush back with a gloved hand and a rag. It should cut out within about a second.
- Press the red button while it turns. It must stop, and stay stopped when you release it.

The Pi runs ordinary Linux, so its software could hang. **The red button is your real stop.** Keep a hand near it, and press it before you touch the robot.

## 3. Try the test duct

Set up the duct as in [Assembly](ASSEMBLY.md), with both ends open and in reach.

1. Press the red button, put the robot in brush first, take your hands away, then release the button.
2. **Hold to look** first, all the way. Take photos on the way.
3. **Hold to back out.** Keep the tether from bunching up.
4. Put in a little dry lint and fit the vacuum. Then **Hold to sweep**. It stops by itself after about 12 in (300 mm) and asks you to back up a little.
5. After three jams it stops for good. Press the red button, unplug it, and pull it out gently by the ring.

The distance it shows is worked out from the motor, so it's wrong when the wheels slip. Read the marks on the tether, and type the nearest one in.

**Get the report** saves the photos and a chart of how hard the motor worked. The Pi keeps a copy in `runs/`.

## Try it without a robot

```bash
pip install ./software
ventcrawler demo
ventcrawler demo --plug 600
```

The second one puts a clump in the way.
