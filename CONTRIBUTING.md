# Contribute a correction or a device example

A volunteer can report a problem without writing code. [Open an issue](https://github.com/sukhsandhu/nsw-community-toolkit/issues), name the sheet or feature, describe what you tried and what happened, and tell us what you expected. For a public service detail, include the provider's own page and the date you checked it. Use a blank sheet or invented example so details about visitors stay private.

## A print correction you can reproduce

On 8 December 2026, a test of the print pack used the same sheet data in two UTF-8 formats. The [earlier print command](https://github.com/sukhsandhu/nsw-community-toolkit/blob/86afba782018af75da0e0cda4d5d7b60a4874b16/build_print_pack.py) accepted the plain file but stopped at the first character of the other. That file had a UTF-8 signature, three bytes some editors add before the text. A volunteer could lose the ability to print a handout without changing a single word.

The corrected command reads either format. From the repository folder, use Python 3.10 or later to run the [regression test](test_print_pack.py).

```console
python -m pip install reportlab
python -m unittest -v test_print_pack
```

The test copies [digital-inclusion/sheets.json](digital-inclusion/sheets.json) into two temporary files, adds a signature to one, and runs the ordinary print command on each. It reports **OK** when the two PDF files are identical. A skipped test means ReportLab still needs to be installed for the Python running the test.

## A fictional device example a venue can contribute

Suppose the welcome desk wants to see the reported state of a door sensor. In this example the sensor supplies a reading and has no power controls. Start with a made-up name and the smallest input needed to show the behaviour.

```json
[{"entity_id": "binary_sensor.welcome_door", "state": "on", "attributes": {"friendly_name": "Welcome room door"}}]
```

Run the [example test](test_device_desk.py) from the repository folder.

```console
python -m unittest -v test_device_desk.DeviceTests.test_fictional_welcome_room_door_sensor
```

The test substitutes the sample for a server response. It checks that `HomeAssistant.states()` returns one entity named **Welcome room door** with the reported state **on**, and that the entity's `can_switch` property is false. The test runs offline without opening a window. Describe this result as a synthetic example. A claim about a particular model of equipment needs a separate observation on that model.

To suggest another case, include the fictional input, the expected display and whether power controls should be available. Run the check and record the result. Keep live addresses, tokens, serial numbers and visitor details out of the report.

## Send an edit

Fork the repository and make one change on a branch. For a published handout, edit its Markdown copy and the corresponding entry in `sheets.json` in the same folder. Rebuild its PDF using the command in the [project index](README.md), then check the page at actual size for legibility and writing space. Open a pull request with the before-and-after wording or behaviour, the checks you ran and any part you could not verify.
