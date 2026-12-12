# The most the client itself requests at once. Whether the server takes more is unknown.
_BATCH = 5
# Index of the added choice, the same as ALL in resources/main/box-opener.js.
_ALL = 2


def _wait(seconds):
    return lambda callback: BigWorld.callback(seconds, lambda: callback(None))


def _boxes_view():
    from gui.impl.gen import R
    windows = dependency.instance(IGuiLoader).windowsManager
    return windows.getViewByLayoutID(R.views.mono.lootbox.main())


def _opening_options(original, event_name, category):
    options = tuple(original(event_name, category))
    # The client offers a single option for boxes it opens only one at a time.
    if len(options) != _ALL:
        return options
    box = dependency.instance(ILootBoxSystemController).getBox(event_name, category)
    count = box.getInventoryCount() if box is not None else 0
    return options + (count,) if count else options


def _update_counters(original, view, model=None):
    if model is None:
        # One transaction: in between, the client would find the choice above the stock and reset it.
        with view.viewModel.transaction() as model:
            _update_counters(original, view, model)
        return
    original(view, model=model)
    if not view._Home__isOpeningInProgress:
        view._Home__updateOpeningOptions(model=model)


def _unlock_boxes_view():
    # Until a reward view or this event comes, the view shows its loader and ignores ESC.
    from gui.shared import EVENT_BUS_SCOPE, events, g_eventBus
    event = events.LootBoxSystemEvent
    g_eventBus.handleEvent(event(event.OPENING_ERROR), scope=EVENT_BUS_SCOPE.LOBBY)


def _show_rewards(event_name, rewards, boxes):
    from gui.lootbox_system.base.common import ViewID, Views
    from gui.server_events.bonuses import getMergedBonusesFromDicts
    Views.load(ViewID.AUTOOPEN, event_name, getMergedBonusesFromDicts(rewards), boxes)


@adisp_process
def _open_all(event_name, category, count, pause):
    view, opened, rewards, boxes = _boxes_view(), 0, [], {}
    try:
        from gui.shared.gui_items.processors.loot_boxes import LootBoxSystemOpenProcessor
        while opened < count:
            if opened:
                yield _wait(pause)
            if _boxes_view() != view:
                break
            box = dependency.instance(ILootBoxSystemController).getBox(event_name, category)
            size = min(_BATCH, count - opened, box.getInventoryCount() if box is not None else 0)
            if size < 1:
                break
            result = yield LootBoxSystemOpenProcessor(box, size).request()
            if not result.success:
                # The processor has told the player why.
                break
            opened += size
            boxes[box.getID()] = opened
            rewards.extend(result.auxData['bonus'])
    except Exception as exc:
        _warn(exc)
    _info('Opened %d of %d, %s' % (opened, count, category))
    if _boxes_view() != view:
        return
    try:
        if rewards:
            _show_rewards(event_name, rewards, boxes)
            return
    except Exception as exc:
        _warn(exc)
    _unlock_boxes_view()


def _return_to_boxes(original, state):
    original(state)
    try:
        from gui.impl.lobby.lootbox_system.states import LootBoxAutoOpenState
        # Recorded, closing the reward list leads back to the boxes instead of the garage.
        state.addNavigationTransition(state.getMachine().getStateByCls(LootBoxAutoOpenState), record=True)
    except Exception as exc:
        # An error here would stop the garage from loading.
        _warn(exc)
