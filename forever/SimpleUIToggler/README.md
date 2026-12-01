# Simple UI Toggler (`SimpleUIToggler`)

A lightweight, accessibility-friendly World of Warcraft addon that lets you selectively show or hide individual UI elements and adjust UI scaling from a clean, large-font control panel.

Designed with **high readability** in mind—featuring oversized checkboxes, clear labels, persistent saved settings, and an instant UI Scale slider—so players on large monitors or with visual impairments can declutter their screen without hiding essential controls.

---

## Features

* **Selective UI Toggling:** Check or uncheck the UI elements you want to control, then click **Toggle On/Off** to hide or restore them together:
  * Minimap
  * Chat Frame (including tabs and side buttons)
  * Quest Tracker
  * Action Bar 1, Action Bar 2, and Action Bar 3
  * Pet Bar
  * Stance / Form / Aura Bar
  * Micro Menu
  * Bags Bar
* **Persistent Saved States (`SavedVariables`):** Automatically remembers your checkbox selections, hidden/visible UI states, and UI Scale across logins and reloads.
* **Live UI Scale Slider (70% – 115%):** Smoothly adjust your overall interface scale with live percentage feedback; applies automatically on mouse release to prevent UI jumping while dragging.
* **Large, High-Contrast Interface:** Uses `GameFontNormalLarge` throughout for effortless readability on large screens.
* **Movable & Lightweight:** Drag the control panel anywhere on your screen, close it with `X`, and reopen it anytime with `/uitoggle`.

---

## Installation

1. Download **`SimpleUIToggler.toc`** and **`SimpleUIToggler.lua`** from the [GitHub Repository](https://github.com).
2. Place both files inside a folder named **`SimpleUIToggler`** in your World of Warcraft AddOns directory:
   ```text
   <World of Warcraft Folder>/Interface/AddOns/SimpleUIToggler/
   ├── SimpleUIToggler.toc
   └── SimpleUIToggler.lua
   ```
3. Launch the game (do a fresh launch on first install so WoW registers `SavedVariables`).
4. On the **Character Selection** screen, click **AddOns** and ensure **Simple UI Toggler** is enabled.

*(Built for Interface `16001` / modern WoW UI architecture.)*

---

## Usage

* **Open / Close the Control Panel:** Type **`/uitoggle`** in chat (or bind `/uitoggle` to a macro/hotkey such as `F12` for one-key access).
* **Toggle Selected Elements:** Check the boxes next to the UI elements you wish to hide or show, then click **Toggle On/Off**.
* **Adjust UI Scale:** Drag the **UI Scale** slider between **70%** and **115%** and release the mouse button to apply.

> **Note on Combat Lockdown:** Due to Blizzard's combat UI restrictions, protected action bars (such as Action Bars, Pet Bar, and Stances) cannot be hidden or shown while actively in combat and may automatically reappear when entering combat. Toggle your bars while out of combat for best results.

---

## Author

Created by **Raylex Lee** ([raylexlee.github.io/forever](https://raylexlee.github.io/forever))

## License

Licensed under the [MIT License](LICENSE).

