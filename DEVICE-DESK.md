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

Use the [keyboard-only walkthrough](#keyboard-only-walkthrough) to practise in the demo room before connecting.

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

## Keyboard-only walkthrough

A volunteer opening a hall can check the fan from the keyboard. The demo starts with the fictional Hall fan off. It needs no server or credentials.

1. Start `python device_desk.py`. With the window active, press **F6** to focus the device list. On first use the Hall fan is selected. Use the arrow keys to move between devices.
2. Press **F7** to enlarge the list, controls and status text. Press it again to return to the original size. You can also tab to **Large type (F7)** and press **Space**. On a keyboard with media keys you may need to hold **Fn** with a function key.
3. With the Hall fan selected and off, press **Tab** to reach **Turn on**, then **Space**. Read the fan's new state in its row and the reported state in the message below. **F5** refreshes the list and keeps the selected device when it is still available.
4. Press **F6**, then **Down** three times to select **Hall temperature** in the demo. The power buttons are disabled for this sensor. Press **F6** whenever you want to return to the list.

This lets a volunteer move straight back to the equipment list or reread its state without hunting for the mouse. Function keys change the display, refresh it or move focus. Power changes require a separate button press.

Repeat the same keyboard sequence automatically on a computer with a graphical desktop using `python -m unittest -v test_keyboard`. A skipped display test means the keyboard sequence still needs to be checked on a desktop.

## Verify or adapt

Run `python -m unittest -v test_device_desk`. The tests use synthetic devices and a local test server. The application uses Python's standard library. The separate print pack generator uses ReportLab.

[Home Assistant REST API](https://contributors.home-assistant.io/core/internals/rest-api/) · [Lights](https://www.home-assistant.io/integrations/light/) · [Fans](https://www.home-assistant.io/integrations/fan/) · [Switches](https://www.home-assistant.io/integrations/switch/)
