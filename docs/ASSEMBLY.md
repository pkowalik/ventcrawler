# Assembly

Allow a relaxed weekend, not counting printing.

> **Status:** nobody has built one yet. These steps come from the 3D model. If something doesn't fit, please open an issue.

> **This is a bench prototype, for a loose test duct only.** Read [Safety](../README.md#safety) first, and have someone qualified check the design and the wiring before you power it up.

Print settings are in the [README](../README.md#print-settings). Software steps are in [Setup](SETUP.md).

**Tools:** 3D printer, Soldering iron, Multimeter, 1.5, 2 and 2.5 mm hex keys, 14 mm wrench and a deep 14 mm socket, Crimping tool for wire rope, Wire strippers and cutters, Utility knife, Sandpaper, Calipers, Luggage scale, 25 kg or more, Shop vacuum with a 57 mm (2 1/4 in) hose end, Safety glasses, Work gloves, Dust mask.

## Before you start

1. **Know what this is for**
   - This is a bench prototype. Use it only in a loose test duct on your bench or floor.
   - Don't put it in a real dryer vent yet. Two parts need a redesign first: its front end can come off and stay in the duct, and its rear arms can catch on the way out. Lint or a robot left in a vent can start a fire or block a gas dryer's exhaust.
   - The test duct is smooth, rigid metal, 100 mm (4 in) across. Not foil, plastic, or ribbed semi-rigid duct.

2. **Measure the parts you bought**
   - Do this before you print.
   - Camera head: 5.5 mm or less, and it must slide through the hollow rod.
   - Rod: M10 × 1, 150 mm long. Bearings: 19 mm and 10 mm outside.
   - Motor: 20 mm across, with two M2.5 holes 15 mm apart in its face. Those are from memory, so check them.
   - Hose end: 57 mm. If yours differs, change the cuff.

3. **Load the software**
   - Follow the setup guide for the Raspberry Pi's card.
   - It's easier now than when it's in the box.

## Put it together

4. **Melt three inserts into the pod**
   - Set the iron to about 240 °C and let each insert sink in level under its own weight.
   - Work somewhere airy.
   - One in the outside of one cheek of each pair, where the hole is wider.

5. **Melt three inserts into the head**
   - Set the iron to about 240 °C and let each insert sink in level under its own weight.
   - Work somewhere airy.
   - The arm screws pull on these, so keep them straight.

6. **Melt three inserts into the ring gear**
   - Set the iron to about 240 °C and let each insert sink in level under its own weight.
   - Work somewhere airy.
   - Wipe off any plastic that squeezes out.

7. **Melt three inserts into the brush hub**
   - Set the iron to about 240 °C and let each insert sink in level under its own weight.
   - Work somewhere airy.
   - Into the front rim, between the slots.

8. **Melt an insert into each front arm**
   - Set the iron to about 240 °C and let each insert sink in level under its own weight.
   - Work somewhere airy.
   - In the side with the wider hole.

9. **Melt an insert into each rear arm**
   - Set the iron to about 240 °C and let each insert sink in level under its own weight.
   - Work somewhere airy.
   - In the side with the wider hole.

10. **Melt four inserts into the box**
   - Set the iron to about 240 °C and let each insert sink in level under its own weight.
   - Work somewhere airy.
   - In the tops of the corner posts.

11. **Press the bearings into the wheels**
   - Press each one in until it stops against the lip.
   - Then roll a rubber ring into each groove.

12. **Fit the wheels in their arms**
   - Two kinds of arm: the front three hold their wheel at a tilt.
   - Slide in each wheel with a thin washer on the bearing's flat side and a printed spacer on the other.
   - Use six M3 × 14 flat screws. Pull hard on each wheel to check it. Every wheel must spin freely, with no side play.

13. **Solder the motor's wires**
   - Solder the capacitor across the motor's two terminals, close to the metal can.
   - Solder on the end of the long two-core wire. Cover both joints with heat-shrink tube.
   - Never connect more than 9 V.

14. **Screw the motor into the pod**
   - Stick a felt ring round the shaft's collar first, to keep lint out.
   - Use two M2.5 × 10 flat screws from the front.

15. **Close the pod**
   - Pass the wire through the cap's hole and press the cap in.
   - Fill the hole round the wire with silicone, and run a thin line round the cap. Let it cure for a day.
   - This seal keeps lint away from the motor's brushes, so leave no gap.

16. **Glue the motor gear**
   - Try the gear dry: with the ring gear held in place it must turn smoothly.
   - Roughen the shaft, clean it with alcohol, and glue the gear on with its face 1.5 mm off the pod. Keep the glue off the motor.
   - Leave it for a day.

17. **Fit the steel rod**
   - Slide the rod through the pod until its front end is 62 mm in front of the pod's flat face.
   - At the back, add a washer and a nut. Hand tight for now.

18. **Screw the ring gear to the head**
   - Press a large bearing into each side of the head until it stops.
   - Use three M3 × 10 flat screws. Wipe a little grease on the teeth, and no more: lint sticks to it.

19. **Put the head on the rod**
   - Slide on the spacer, then the head. Turn it gently until the gears mesh.
   - Add two nuts. Tighten the first until the head has no play and still turns freely.
   - Hold it there and lock the second against it, with threadlocker on the steel threads.

20. **Lock the back nut**
   - Take off the back nut, put threadlocker on the steel threads, and tighten it firmly.
   - Turn the head by hand. It should feel smooth, with some drag from the motor.

21. **Add the front arms**
   - Glasses on: the springs can jump.
   - Set a spring in each pocket and swing an arm over it, with the wheel outward.
   - Hold all three with a rubber band.

22. **Screw on the brush hub**
   - Three M3 × 25 screws go through the hub and the arms into the head.
   - Tighten them until snug. Each arm must still spring back by itself.
   - Take off the rubber band.
   - Pull on each front arm with the scale to 50 N. These three screws are all that hold the front end on.

23. **Slide in the brush strips**
   - Cut six pieces of strip, 16.5 mm long, and slide them in from the front.
   - Soft nylon only. A wire brush can spark and scratch the duct.

24. **Screw on the nose**
   - It keeps the strips in. Use three M3 × 8 screws.
   - Stick a felt ring inside its middle hole, so that it brushes the rod lightly.

25. **Add the rear arms**
   - Glasses on again.
   - Set a spring in its pocket, press the arm down between the cheeks, and put in an M3 × 25 screw.
   - The bar across the cheeks must stop the arm from swinging right out.

26. **Crimp the pull rope**
   - Gloves and glasses: cut rope is sharp.
   - Practice first, with the ferrules and tool made for this rope.
   - Close a loop round the hollow rod with two ferrules. At the other end, crimp the steel ring on with two more.

27. **Fasten the rope to the rod**
   - Order from the pod: washer, rope loop, washer, nut.
   - Use threadlocker and tighten the nut. The loop must not be able to slip off.

28. **Push in the camera**
   - Feed the camera head in from the back until its face is 3 mm in front of the rod. The rod doesn't turn, so the picture stays level.
   - Hold it at the back with a little silicone.

29. **Bundle the tether**
   - Lay the rope, the camera cable and the motor wire together. Give the two cables 50 mm of slack at the robot, so that a pull lands on the rope alone.
   - Pull the sleeve over all three and shrink tube over its ends.
   - Check that every screw and nut is tight. Nothing may be able to stay behind in the duct.
   - Mark the sleeve every 0.5 m with bright tape, measured from the robot's front. The marks tell you how far in it is, since the robot can't measure that itself.

30. **Pull-test it**
   - Glasses on, and nobody in line with the rope.
   - Hook the robot's three rear arms behind something padded. Pull the ring with the scale to 150 N (15 kg) for ten seconds.
   - Do this on the bench only. In a duct, pull with no more than a gentle hand, about 50 N (5 kg).
   - Look for slipped ferrules, bent arms and white marks in the plastic. Do this again after every time that it gets stuck.

31. **Mount the boards in the box**
   - Set the Pi on its four posts with M2.5 screws.
   - Change the motor driver's current limit first: swap its 30 kΩ limit resistor for 64 kΩ, or the nearest you can buy, so that it limits at about 1 A.
   - Stick the other four on the rails with foam tape. The 9 V board's socket lines up with the slot in the front.

32. **Set and measure the power**
   - Do this with nothing else joined.
   - Set the 9 V board to 9 V, as its maker's guide shows. It can give up to 20 V, which would destroy the motor and driver.
   - Plug in the adapter and check for 9 V with a meter. Don't go on with any other reading.
   - Join the 5 V converter and set it to 5.0 to 5.1 V. Unplug.

33. **Fit the fuse holder and gland**
   - Put a 2 A slow-blow fuse in the holder. Never use a bigger one.
   - Tighten both from inside.

34. **Wire the power**
   - Use 20 AWG wire.
   - 9 V + goes to the fuse, and from the fuse to the 5 V converter and to one side of the stop button.
   - The button's other side goes to the current sensor's VIN +. VIN − goes to the driver's power +.
   - Put a second fuse, 1 A fast, in one of the motor's two wires, right at the driver.
   - No other wire may feed the driver. Never bridge the button: it's the only thing meant to cut the motor.
   - Put the large capacitor across the driver's + and −, stripe to −. Join every GND.

35. **Wire the Pi**
   - Converter 5 V to pins 2 and 4, GND to pin 6.
   - Driver: IN1 to GPIO12 (pin 32), IN2 to GPIO13 (pin 33).
   - Current sensor: 3.3 V pin 1, SDA pin 3, SCL pin 5, GND pin 9.
   - Stop sense: driver power + to GPIO17 (pin 11) through 20 kΩ, and pin 11 to GND through 10 kΩ.
   - Check with a meter: no short from 9 V, 5 V or 3.3 V to GND.

36. **Bring in the tether**
   - Pass the sleeve through the gland and tighten it. Tie a knot-free loop of the sleeve inside, so that a tug can't reach the boards.
   - The steel ring stays outside the box, in your hand.
   - Motor wire to the driver's two outputs. Camera plug to the Pi's USB port through the adapter.

37. **Close the box**
   - Fit the stop button in the lid, with its rubber ring outside, and join its two wires: use the normally closed pair.
   - Use four M3 × 8 screws. Check that no wire is pinched.

38. **Test it on the bench**
   - Glasses on. Keep fingers, hair and sleeves away from the brush and gears.
   - Plug in and start it slowly from the phone page. The head should turn, and stop when you let go of the control.
   - Press the red button: it must stop at once, and stay stopped when you release it. Press it before every use.
   - Hold the brush back with a gloved hand and a rag for a moment. The software should cut the motor within a second.
   - Turn off the phone's Wi-Fi while the head turns. It must stop.
   - Run it for 10 minutes. The motor pod must stay cool enough to hold.

39. **Try it in a test duct**
   - Buy up to 1.5 m of smooth 100 mm rigid duct. File or tape its cut edges, and tape it to the floor. Keep both ends open and in reach.
   - Wear gloves and glasses. Hold the red button down until your hands are clear of the duct.
   - Drive in, back out, then switch off and pull it out gently by the ring. Do this until it works every time.
   - If it slips, wipe the rubber rings with alcohol.
   - Then try a little dry lint, with a shop vacuum at one end and its filter clean. Do that outdoors or in a clear space, away from flames, and empty the vacuum outdoors.
   - After each run, count the parts on the robot: six wheels, six rubber rings, six strips.

40. **Fit the vacuum cuff**
   - For the lint test. Put the robot in the end of the test duct, brush first.
   - Slide the cuff over the duct, with the tether in its slot, and push in the vacuum hose. Tape the gaps.
   - Empty the vacuum first, and fit a clean filter. Wear a dust mask.
   - The vacuum must run whenever the brush turns.

41. **If it gets stuck**
   - Press the red button and unplug the box.
   - Pull the steel ring straight out, steady and gentle, no harder than about 50 N (5 kg). Never jerk it or wrap it round your hand.
   - If it won't come, take the test duct apart. That's why it mustn't be in a wall yet.
   - Please tell us what caught.

42. **Don't put it in a real vent yet**
   - Wait until the front end is held by the rod itself, the rear arms fold on the way out, and someone qualified has checked both in a test duct with elbows.
   - Even then it would only be for a duct that's off the dryer, open at both ends, smooth, rigid and no longer than 4 m. It would never be for flues, chimneys, or bathroom or kitchen exhausts.
   - Until then, clean your vent with a brush kit or have a professional do it.

43. **Clean the robot**
   - Unplug it. Pull lint off the wheels, gears and brush after every duct, and empty the vacuum outdoors.
   - Store it without lint on it.
