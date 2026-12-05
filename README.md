# NSW Community Toolkit

Free tools and editable handouts for residents, neighbourhood groups and volunteers. The service directory covers New South Wales. Community groups elsewhere can adapt the templates or use the device controller at their own venue.

## Control equipment at a shared venue

[Community Device Desk](DEVICE-DESK.md) lets a volunteer operate lights, fans and switches exposed by a Home Assistant server. Other entities appear with their reported state. A separate directory opens the venue's own printer, router or other device web pages. Try the offline room with `python device_desk.py`.

## Print or copy a sheet

[Download the three-page A4 print pack](community-print-pack.pdf?raw=true). Print the page you need at actual size. For screen readers, larger type, translations or editing, start from the text versions below.

| Sheet | Use it when |
| --- | --- |
| [Find local help in NSW](local-help.md) | Someone needs food support, a local library or a way to speak to Service NSW. PDF page 1. |
| [Community event notice](event-notice.md) | An organiser needs to publish the cost, timing, access details and a contact in one place. PDF page 2. |
| [Volunteer shift handover](volunteer-handover.md) | Two volunteers need to agree on the next task, its owner and its deadline. PDF page 3. |

## Adapt the materials

Copy a text file and replace the prompts with local details. Add a phone option wherever possible so people can act on a printed copy. Keep completed handover forms and personal details off the public repository.

To make a local print pack, edit the titles, sections and writing prompts in [sheets.json](sheets.json). With Python 3.10 or later, run the following commands from this folder.

```console
python -m pip install reportlab
python build_print_pack.py sheets.json my-community-pack.pdf
```

The generator also accepts a shorter list of sheets. For example, keep just the event sheet to produce a single-page notice.

## Sources and corrections

Service details were checked on 5 December 2026 using [Ask Izzy](https://askizzy.org.au/), the [NSW Government food support guide](https://www.nsw.gov.au/money-and-taxes/cost-of-living-hub/food-and-groceries), the [State Library's NSW library finder](https://eresources.sl.nsw.gov.au/find-public-library-nsw) and [Service NSW](https://www.service.nsw.gov.au/contact-us). Each provider manages its own listings.

For a correction, [open an issue](https://github.com/sukhsandhu/nsw-community-toolkit/issues) with the sheet name, the text that needs changing and a public source if available.

Published by Sukh Sandhu. Original materials and code are available under the [MIT license](LICENSE).
