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

## Digital inclusion

Print the [three-page digital inclusion pack](digital-inclusion/print-pack.pdf?raw=true) on A4 at actual size, or edit an individual sheet below.

| Page | Editable sheet | Who can use it |
| --- | --- | --- |
| 1 | [Large-print shared computer sign-out](digital-inclusion/shared-computer-sign-out.md) | A library or community centre can record a loan and check the computer back in. |
| 2 | [Prepare for volunteer device help](digital-inclusion/volunteer-device-help.md) | A visitor and volunteer can pick one task to practise and record the steps to try again at home. |
| 3 | [Make phone text larger](digital-inclusion/enlarge-phone-text.md) | An iPhone or Android user can adjust the text, test it in a familiar app and change it back. |

Venue volunteers can also [try the keyboard-only Device Desk walkthrough](DEVICE-DESK.md#keyboard-only-walkthrough) with the offline Hall fan demo.

The printable pages read their wording from [digital-inclusion/sheets.json](digital-inclusion/sheets.json). When changing a published sheet, update both that file and its editable Markdown copy. After installing ReportLab, rebuild with `python build_print_pack.py digital-inclusion/sheets.json digital-inclusion/print-pack.pdf`.

## Venue access and first visits

[Download the three A4 sheets](access-and-welcome/print-pack.pdf?raw=true) or edit an individual page. Before posting, fill in the local details, confirm the welcome arrangements (including support people) and check the phone number or staffed desk hours.

| Page | Editable sheet | When to use it |
| --- | --- | --- |
| 1 | [Venue access walkthrough](access-and-welcome/venue-access-walkthrough.md) | Walk the route a visitor will take. Record barriers, unknowns and the next action. |
| 2 | [First-visit welcome sheet](access-and-welcome/first-visit-welcome.md) | Tell a newcomer what happens on arrival, what it costs and who can greet them. |
| 3 | [Large-print change-of-venue notice](access-and-welcome/change-of-venue.md) | Put it at the old entrance so visitors can find the new one or reach a person offline. |

To adapt the PDF, change [the print source](access-and-welcome/sheets.json) and the matching editable page, then run `python build_print_pack.py access-and-welcome/sheets.json access-and-welcome/print-pack.pdf` with ReportLab installed.

For venue planning, the NSW Government covers step-free entry, bathrooms, public transport and sharing access information before an event. Guidance checked 8 December 2026. [Accessible events](https://www.nsw.gov.au/nsw-government/equity-and-diversity/disability-employment/accessibility/accessible-events)

## Adapt the original community sheets

Copy a text file and replace the prompts with local details. Add a phone option wherever possible so people can act on a printed copy. Keep completed handover forms and personal details off the public repository.

To make a local print pack, edit the titles, sections and writing prompts in [sheets.json](sheets.json). With Python 3.10 or later, run the following commands from this folder.

```console
python -m pip install reportlab
python build_print_pack.py sheets.json my-community-pack.pdf
```

The generator also accepts a shorter list of sheets. For example, keep just the event sheet to produce a single-page notice.

## Sources and corrections

Service details were checked on 5 December 2026 using [Ask Izzy](https://askizzy.org.au/), the [NSW Government food support guide](https://www.nsw.gov.au/money-and-taxes/cost-of-living-hub/food-and-groceries), the [State Library's NSW library finder](https://eresources.sl.nsw.gov.au/find-public-library-nsw) and [Service NSW](https://www.service.nsw.gov.au/contact-us). Each provider manages its own listings.

The [contribution guide](CONTRIBUTING.md) shows a corrected print problem and a fictional device example you can run offline. For a small wording correction, [open an issue](https://github.com/sukhsandhu/nsw-community-toolkit/issues) with the sheet name, the suggested change and how you checked it.

Published by Sukh Sandhu. Original materials and code are available under the [MIT license](LICENSE).
