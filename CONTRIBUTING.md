# Contributing

Two parts stand between this prototype and a real duct. **Solving them is the most useful thing you can do.**

1. **Hold the front end on the rod.** Something like a longer rod, with a washer and locknut in front of the nose, so that nothing can stay behind if a screw or arm breaks.
2. **Make the rear arms fold on the way out**, or trail in both directions.

Please test changes in a loose duct with real elbows, and send photos or video of what caught.

- **Built one:** open an issue with photos, the pull-test results and how the bench tests went.
- **Something doesn't fit:** open an issue with the part name, your printer and a photo.
- **Code:** run the tests first.

```bash
pip install "./software[dev]"
cd software
python -m pytest
```

- **Changing when the robot stops?** Those rules are in `software/ventcrawler/crawler.py`, and each has a test. Keep it that way.
- The 1.5 m limit on duct length is on purpose. Please don't raise it before the two parts are solved.
- **Changed a part:** include both the STEP and STL files.
