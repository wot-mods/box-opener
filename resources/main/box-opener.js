// Adds the choice "All (60)" beside the client's "1" and "5": its own switch shows only two options.
// Index in openingOptions, the same as _ALL in src/opener.py.
const ALL = 2;
// Class names of the client. If an update renames them, only the new choice is missing.
const SWITCH = 'Select_df60c8c6';
const ITEM = 'Select_switcherItem_4623ba80';
const MARK = 'Switcher_selectedOverlay_959b7a8f';
const MARKED_ITEM = 'Switcher_selectedItem_c6995287';
const DISABLED = 'Switcher_base__disabled_863a5f47';

let control = null;
let added = null;

const inside = (node, name) => Array.from(node.getElementsByClassName(name));
const selected = () => window.model.home.selectedOpeningOption;
const choose = (index) => window.model.home.onOpeningOptionChanged({ openingOption: index });

function label(count) {
    const amount = inside(control, ITEM)[1].textContent.replace(/\d+/, count);
    return `${window.R.strings.menu.carousel_tank_filter.all()}\u00a0(${amount})`;
}

function chooseFive(event) {
    // While "All" is chosen, the client's switch would go to "1" wherever it is clicked.
    if (selected() === ALL && inside(control, ITEM)[1].contains(event.target)) {
        event.stopPropagation();
        choose(1);
    }
}

function add(nextControl) {
    control = nextControl;
    control.addEventListener('click', chooseFive);
    added = control.cloneNode(true);
    added.style.marginLeft = '4rem';
    inside(added, SWITCH)[0].classList.remove(DISABLED);
    inside(added, ITEM)[0].remove();
    for (const name of [MARK, MARKED_ITEM]) {
        inside(added, name)[0].style.transform = 'none';
    }
    // A second click gives the choice back: with fewer than 5 boxes the client's switch is disabled.
    added.addEventListener('click', () => choose(selected() === ALL ? 0 : ALL));
    control.parentNode.insertBefore(added, control.nextSibling);
}

function remove() {
    if (added) {
        added.remove();
        inside(control, MARK)[0].style.display = '';
    }
    control = added = null;
}

function update() {
    const option = window.model.home.openingOptions[ALL];
    const count = option && option.value;
    const view = inside(document, SWITCH).find((node) => !added || !added.contains(node));
    // Controls > control > tooltip area > switch
    const found = view && view.parentNode.parentNode;
    if (!count || found !== control || (added && !added.parentNode)) {
        remove();
    }
    if (!count || !found) {
        return;
    }
    if (!added) {
        add(found);
    }
    const text = label(count);
    for (const item of inside(added, ITEM)) {
        const line = item.getElementsByTagName('span')[0];
        if (line.textContent !== text) {
            line.textContent = text;
        }
        // The items have a fixed width. The client's font needs about 8rem per character here.
        item.style.width = `${text.length * 8 + 14}rem`;
    }
    const isAll = selected() === ALL;
    inside(added, MARK)[0].style.display = isAll ? '' : 'none';
    inside(control, MARK)[0].style.display = isAll ? 'none' : '';
}

function frame() {
    try {
        update();
    } catch (error) {
        console.error('[box-opener]', error);
        return;
    }
    requestAnimationFrame(frame);
}

engine.whenReady.then(frame);
