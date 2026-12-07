"""A desktop control panel for shared spaces using Home Assistant."""

import argparse
import ipaddress
import json
import os
import re
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


POWER_DOMAINS = {"fan", "light", "switch"}
ENTITY_ID = re.compile(r"[a-z0-9_]+\.[a-z0-9_]+")


@dataclass(frozen=True)
class Entity:
    key: str
    name: str
    state: str

    @property
    def domain(self):
        return self.key.split(".", 1)[0]

    @property
    def can_switch(self):
        return self.domain in POWER_DOMAINS and self.state in {"on", "off"}


def check_action(entity, action):
    if not entity.can_switch or not ENTITY_ID.fullmatch(entity.key) or action not in {"on", "off"}:
        raise ValueError("Choose an available light, fan or switch and an on/off action.")


class Demo:
    def __init__(self):
        self.rows = [
            Entity("fan.hall", "Hall fan", "off"),
            Entity("light.welcome", "Welcome desk light", "on"),
            Entity("switch.sign", "Noticeboard light switch", "off"),
            Entity("sensor.temperature", "Hall temperature (°C)", "21.4"),
        ]

    def states(self):
        return list(self.rows)

    def power(self, entity, action):
        check_action(entity, action)
        self.rows = [Entity(e.key, e.name, action) if e.key == entity.key else e for e in self.rows]


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def base_url(url, allow_local_http):
    parts = urlsplit(url.strip())
    if (parts.scheme not in {"http", "https"} or not parts.hostname or parts.username is not None
            or parts.password is not None or parts.query or parts.fragment or parts.path.rstrip("/")):
        raise ValueError("Enter the base server address, including https:// and the port if needed.")
    host = parts.hostname.lower()
    if parts.scheme == "http":
        if host != "localhost":
            try:
                address = ipaddress.ip_address(host)
                loopback = address.is_loopback
                local = any(address in network for network in LOCAL_NETS)
            except ValueError:
                loopback = False
                local = host.endswith(".local")
            if not loopback and not (allow_local_http and local):
                raise ValueError("Use HTTPS, or enable --allow-local-http for a trusted private address.")
    return parts.geturl().rstrip("/")


LOCAL_NETS = tuple(ipaddress.ip_network(n) for n in (
    "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "fc00::/7", "fe80::/10"))


def device_pages(path):
    entries = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(entries, list) or not entries:
        raise ValueError("Provide a nonempty JSON list of named device pages.")
    pages = {}
    for row in entries:
        if not isinstance(row, dict):
            raise ValueError("Each device needs a name and a web address.")
        name, url = row.get("name"), row.get("url")
        if not isinstance(name, str) or not name.strip() or name.strip() in pages:
            raise ValueError("Give each device a distinct, nonempty name.")
        if not isinstance(url, str) or any(c.isspace() or c == chr(92) for c in url):
            raise ValueError(f"Invalid device address for {name}.")
        parts = urlsplit(url)
        if (parts.scheme not in {"http", "https"} or not parts.hostname or parts.username is not None
                or parts.password is not None or parts.query or parts.fragment):
            raise ValueError(f"Use an HTTP or HTTPS address without embedded credentials or query for {name}.")
        pages[name.strip()] = url
    return pages


class HomeAssistant:
    def __init__(self, url, token, allow_local_http=False):
        self.url = base_url(url, allow_local_http)
        self.token = token.strip()
        if not self.token:
            raise ValueError("Enter a Home Assistant access token.")
        self.opener = build_opener(NoRedirect())

    def _request(self, endpoint, payload=None):
        body = json.dumps(payload).encode() if payload is not None else None
        request = Request(self.url + "/api/" + endpoint, data=body, headers={
            "Authorization": "Bearer " + self.token, "Content-Type": "application/json"})
        try:
            with self.opener.open(request, timeout=8) as response:
                return json.load(response)
        except HTTPError as error:
            raise ValueError(f"Home Assistant returned HTTP {error.code}. Check the server address and account access.") from error
        except (URLError, OSError, ValueError) as error:
            raise ValueError("Could not read a response. Check the connection and refresh the device list.") from error

    def states(self):
        result = self._request("states")
        if not isinstance(result, list):
            raise ValueError("The server returned an unexpected list of entities.")
        rows = []
        for item in result:
            if not isinstance(item, dict):
                continue
            key, state = item.get("entity_id"), item.get("state")
            if not isinstance(key, str) or not ENTITY_ID.fullmatch(key) or not isinstance(state, str):
                continue
            attrs = item.get("attributes") or {}
            name = attrs.get("friendly_name") if isinstance(attrs, dict) else None
            rows.append(Entity(key, name if isinstance(name, str) and name else key, state))
        return sorted(rows, key=lambda e: (e.name.casefold(), e.key))

    def power(self, entity, action):
        check_action(entity, action)
        self._request(f"services/{entity.domain}/turn_{action}", {"entity_id": entity.key})


class Desk:
    def __init__(self, root, allow_local_http=False, pages_path=None):
        import tkinter as tk
        from tkinter import font, ttk

        self.root = root
        self.allow_local_http = allow_local_http
        self.pages_path = pages_path
        self.api = Demo()
        self.rows = {}
        self.busy = False
        self.pool = ThreadPoolExecutor(max_workers=1)
        root.title("Community Device Desk")
        root.minsize(640, 370)
        box = ttk.Frame(root, padding=16)
        box.pack(fill="both", expand=True)
        self.mode = tk.StringVar(value="Demo room")
        self.status = tk.StringVar()
        self.large_type = tk.BooleanVar(value=False)
        self.style = ttk.Style(root)
        self.fonts = [font.nametofont(name, root=root) for name in
                      ("TkDefaultFont", "TkTextFont", "TkHeadingFont", "TkMenuFont")]
        self.original_sizes = [face.cget("size") for face in self.fonts]
        self.style.configure("Treeview", font="TkDefaultFont")
        self.style.configure("Treeview.Heading", font="TkHeadingFont")
        self.style.configure("TButton", font="TkDefaultFont")
        self.style.configure("TCheckbutton", font="TkDefaultFont")
        self.style.configure("TLabel", font="TkDefaultFont")
        header = ttk.Frame(box)
        header.pack(fill="x")
        ttk.Label(header, textvariable=self.mode, font="TkHeadingFont").pack(side="left")
        ttk.Button(header, text="Device web pages", command=self.open_directory).pack(side="right")
        ttk.Checkbutton(header, text="Large type (F7)", variable=self.large_type,
                        command=self.apply_type).pack(side="right", padx=8)
        grid = ttk.Frame(box)
        grid.pack(fill="both", expand=True, pady=10)
        self.tree = ttk.Treeview(grid, show="headings", columns=("device", "type", "state"), selectmode="browse")
        for col, title, width in (("device", "Device or entity", 270), ("type", "Type", 130), ("state", "State", 120)):
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width)
        scroll = ttk.Scrollbar(grid, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", lambda _: self.buttons())
        bar = ttk.Frame(box)
        bar.pack(fill="x")
        self.on = ttk.Button(bar, text="Turn on", command=lambda: self.change("on"))
        self.off = ttk.Button(bar, text="Turn off", command=lambda: self.change("off"))
        self.refresh = ttk.Button(bar, text="Refresh", command=lambda: self.fetch(self.api))
        self.connect = ttk.Button(bar, text="Connect to server", command=self.connection_dialog)
        self.demo = ttk.Button(bar, text="Demo room", command=lambda: self.fetch(Demo()))
        for index, button in enumerate((self.on, self.off, self.refresh, self.connect, self.demo)):
            button.grid(row=index // 3, column=index % 3, sticky="w", padx=(0, 6), pady=2)
        ttk.Label(box, text="F6: device list    F5: refresh    F7: text size").pack(anchor="w", pady=(6, 0))
        status_label = ttk.Label(box, textvariable=self.status, wraplength=610)
        status_label.pack(fill="x", pady=(5, 0))
        status_label.bind("<Configure>", lambda event: status_label.configure(wraplength=max(1, event.width)))
        root.bind("<F5>", lambda _: self.refresh.invoke())
        root.bind("<F6>", lambda _: self.focus_devices())
        root.bind("<F7>", lambda _: self.toggle_type())
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.show(self.api, self.api.states(), "")

    def toggle_type(self):
        self.large_type.set(not self.large_type.get())
        self.apply_type()

    def apply_type(self):
        for face, original in zip(self.fonts, self.original_sizes):
            # Tk accepts point sizes (positive) and pixel sizes (negative).
            larger = max(18, original + 4) if original >= 0 else -max(24, abs(original) + 6)
            face.configure(size=larger if self.large_type.get() else original)
        if self.large_type.get():
            base_height = self.style.lookup("Treeview", "rowheight")
            normal = self.root.winfo_pixels(base_height) if base_height else 0
            self.style.configure("LargeType.Treeview", rowheight=max(normal, self.fonts[0].metrics("linespace") + 8))
            self.tree.configure(style="LargeType.Treeview")
        else:
            self.tree.configure(style="Treeview")

    def focus_devices(self):
        self.tree.focus_set()
        keys = self.tree.selection() or self.tree.get_children()[:1]
        if keys:
            key = keys[0]
            self.tree.focus(key)
            self.tree.selection_set(key)
            self.tree.see(key)

    def selected(self):
        keys = self.tree.selection()
        return self.rows.get(keys[0]) if keys else None

    def buttons(self):
        row = self.selected()
        for value, button in (("on", self.on), ("off", self.off)):
            enabled = not self.busy and row and row.can_switch and row.state != value
            button.state(["!disabled"] if enabled else ["disabled"])
        for button in (self.refresh, self.connect, self.demo):
            button.state(["disabled"] if self.busy else ["!disabled"])

    def show(self, api, rows, message):
        same = api is self.api
        old = self.selected() if same else None
        self.api = api
        self.mode.set("Demo room" if isinstance(api, Demo) else "Connected to " + api.url)
        self.rows = {row.key: row for row in rows}
        self.tree.delete(*self.tree.get_children())
        for row in rows:
            self.tree.insert("", "end", iid=row.key, values=(row.name, row.domain, row.state))
        if old and old.key in self.rows:
            self.tree.selection_set(old.key)
            self.tree.focus(old.key)
            self.tree.see(old.key)
        self.status.set(message or f"{len(rows)} entities. Select a light, fan or switch to control it.")
        self.buttons()

    def fetch(self, api, change=None):
        if self.busy:
            return
        self.busy = True
        self.buttons()
        self.status.set("Contacting the server..." if isinstance(api, HomeAssistant) else "Updating demo room...")

        def work():
            if change:
                api.power(*change)
            return api.states()

        future = self.pool.submit(work)

        def finish():
            if not future.done():
                self.root.after(75, finish)
                return
            self.busy = False
            try:
                rows = future.result()
            except (OSError, ValueError) as err:
                # Clear the stale list after a failed refresh or an uncertain action.
                self.show(self.api, [], str(err) + " Use Refresh or Connect to server.")
                return
            message = ""
            if change:
                entity, desired = change
                current = next((row.state for row in rows if row.key == entity.key), "unavailable")
                message = f"{entity.name}: requested {desired}. Reported state: {current}. Refresh to check again."
            self.show(api, rows, message)

        self.root.after(25, finish)

    def change(self, action):
        row = self.selected()
        if row and row.can_switch:
            self.fetch(self.api, (row, action))

    def open_directory(self):
        import tkinter as tk
        from tkinter import filedialog, ttk

        path = self.pages_path or filedialog.askopenfilename(
            parent=self.root, title="Choose a device page directory", filetypes=[("JSON files", "*.json")])
        if not path:
            return
        try:
            pages = device_pages(path)
        except (ValueError, OSError) as err:
            self.status.set(str(err))
            return
        win = tk.Toplevel(self.root)
        win.title("Device web pages")
        box = ttk.Frame(win, padding=12)
        box.pack(fill="both", expand=True)
        selected_name = tk.StringVar(value=next(iter(pages)))
        picker = ttk.Combobox(box, state="readonly", textvariable=selected_name, values=list(pages), width=42)
        picker.pack(fill="x")
        address = tk.StringVar(value=pages[selected_name.get()])
        picker.bind("<<ComboboxSelected>>", lambda _: address.set(pages[selected_name.get()]))
        ttk.Label(box, textvariable=address, wraplength=420).pack(anchor="w", pady=10)
        def open_selected():
            if not webbrowser.open_new_tab(pages[selected_name.get()]):
                self.status.set("Could not open a browser. Use the address shown in Device web pages.")
        ttk.Button(box, text="Open device controls in browser", command=open_selected).pack(anchor="w")
        picker.focus_set()

    def connection_dialog(self):
        from tkinter import simpledialog

        url = simpledialog.askstring("Home Assistant", "Server address, including scheme and port",
                                     initialvalue=os.getenv("HA_URL", "https://"), parent=self.root)
        if not url:
            return
        supplied_url = os.getenv("HA_URL", "").strip().rstrip("/")
        token = os.getenv("HA_TOKEN") if supplied_url and url.strip().rstrip("/") == supplied_url else None
        if not token:
            token = simpledialog.askstring("Home Assistant", "Access token for this server", show="*", parent=self.root)
        if not token:
            return
        try:
            self.fetch(HomeAssistant(url, token, self.allow_local_http))
        except ValueError as err:
            self.status.set(str(err))

    def close(self):
        self.pool.shutdown(wait=False, cancel_futures=True)
        self.root.destroy()


def main():
    import tkinter as tk

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-local-http", action="store_true",
                        help="allow unencrypted HTTP to a private LAN address or .local host")
    parser.add_argument("--device-pages", type=Path, help="named management pages for printers, routers or other equipment")
    args = parser.parse_args()
    root = tk.Tk()
    Desk(root, args.allow_local_http, args.device_pages)
    root.mainloop()


if __name__ == "__main__":
    main()
