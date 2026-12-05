# Community Device Desk

Use one computer at a shared venue to see equipment and operate lights, fans and power switches connected to your Home Assistant server. For example, a volunteer can turn on the welcome desk light and check the hall temperature before opening.

## Try the demo

Download this repository using **Code → Download ZIP**, extract it, and run the following from the extracted folder with Python 3.10 or later and Tk.

```console
python device_desk.py
```

On Windows you can also run `py device_desk.py`. On Linux some distributions package Tk separately as `python3-tk`. Use the system Python distribution's Tk package if needed.

The app starts with four fictional entries and stays offline in demo mode. Select **Hall fan**, choose **Turn on**, and check the new state. Select the hall temperature to see a read-only entry. **Demo room** restores the sample list.

## Connect your own venue

1. Pair the equipment with your Home Assistant installation using the manufacturer's supported integration. Confirm the device works in Home Assistant first. [Integration directory](https://www.home-assistant.io/integrations/)
2. Use a Home Assistant account that has access to the relevant devices. Create a long-lived access token in that account's profile. [Authentication documentation](https://developers.home-assistant.io/docs/auth_api/#long-lived-access-token)
3. In Device Desk choose **Connect to server**. Enter your server's base HTTPS address, including its port where needed, then enter the token. The app keeps the token in memory for the session. For repeat use, the app can read `HA_URL` and `HA_TOKEN` from the process environment when the address matches. Keep tokens out of shared files.
4. Select an available light, fan or switch and choose **Turn on** or **Turn off**. The app sends a request to that specific entity and reads back the server's state. Some devices report changes slowly. Choose **Refresh** to check again.

For a trusted private LAN server that only supports plain HTTP, start the app with `python device_desk.py --allow-local-http` and enter the private IP or a `.local` hostname. Plain HTTP sends the token unencrypted across that connection. Use HTTPS on a shared network. A locally forwarded loopback address also works.

## Printers, routers and other device web pages

Copy [the example directory](device-pages.example.json) to a private file, such as `my-devices.json`. Replace each example address with the management page you normally use for that device. Choose **Device web pages**, select your JSON file, pick the device and open its controls. The address is visible before you open it. Sign in to the device in your browser as usual. Device Desk never handles that login.

You can also launch with `python device_desk.py --device-pages my-devices.json`. This feature works independently of Home Assistant. Keep local addresses and credentials out of the public example.

## Device coverage

The list shows entities the server exposes to your account. A physical device can have several entities. Lights, switches and fans with a known on/off state get power controls. Sensors, unavailable devices and other entity types appear as read-only. Add equipment through its supported Home Assistant integration. Equipment that has no integration needs its manufacturer's own controls.

The panel has no background schedule. Controls act on the selected entity. Network requests run in a background thread and the display distinguishes the requested state from the reported state.

## Verify or adapt

Run `python -m unittest -v test_device_desk`. The tests use synthetic devices and a local test server. The application uses Python's standard library. The separate print pack generator uses ReportLab.

[Home Assistant REST API](https://contributors.home-assistant.io/core/internals/rest-api/) · [Lights](https://www.home-assistant.io/integrations/light/) · [Fans](https://www.home-assistant.io/integrations/fan/) · [Switches](https://www.home-assistant.io/integrations/switch/)
