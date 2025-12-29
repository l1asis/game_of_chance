- [x] color text class ? or just support it in my `Text` class implementation
  - [ ] implement `Formatter` for the `ANSIString` class so that one can use align like `f"{ansistring:^15}"`
        without losing the formatting.
  - [ ] add feature of rainbow styling
  - [ ] Rewrite `ANSIString` in Cython language ?

- [x] "bind" method in `Object` class that will allow me to bind keys to some actions,
      ~~(it will run a thread and then do/redraw something ??)~~
      it doesn't start the thread.
- [x] make a flag called `dynamic` that will show whether the object static or dynamic
      (in order to accomplish this i have to check for bindings ??)
- [x] add vertical and horizontal bars as separate classes (inherits from `Object`)
      ~~(i also have to add `ReadConsoleOutputCharacter` WINAPI binding to the `ConsoleCursor` class,~~
      ~~in order to be able to detect "|" or "-" characters on the way and change them to another,~~
      ~~more appropriate ascii box character)~~
      it doesn't depend on the Windows API
- [x] implement `Options` class 
      ~~(as a child of `Text` ??)~~
      as a child of `Object`
- [ ] flexible (dynamic) positioning of objects inside of the `Menu` class ?
- [ ] improve how the anchor is being handled (at the moment the coder should write handling for the relative positioning by himself)

- [ ] add user prompt for the nickname at the start of the game
  - [ ] it makes sense to implement the `Prompt` class that will inherit from `Object` and will
        will behave as a 'pop-up' or 'dialog-bog'. Also both `draw`, `update` and `loop` should be implemented,
        to allow user make it as a separate event or an event that will prompt something in the way of being connected
        to another object (i.e. `Menu`). In this way it should also block other 'keypress listeners' (also objects) from
        listen to the keys (for example it may be `Options` class connected to the `Menu`)
     - [ ] another way to implement this is allowing only `loop`, so that it will block anything else without dances with drums.
- [ ] add keypress capturing for UNIX systems (currently it is using only Windows API `GetKeyState` function from `user32`)

- [ ] implement the client/server for the Durak game
  - [ ] implement the method in the `DurakCard` class that will batch-print cards ?
- [ ] implement the client/server for the UNO game
- [ ] implement the offline Solitaire game
- [ ] implement the offline Minesweeper game