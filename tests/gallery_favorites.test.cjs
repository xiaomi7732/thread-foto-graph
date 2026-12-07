const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const { test } = require('node:test');
const vm = require('node:vm');

const template = readFileSync(join(__dirname, '..', 'src', 'reply_gallery.html'), 'utf8');
const script = template.match(/<script>([\s\S]*?)<\/script>/)[1];
const key = 'thread-foto-graph:reply-image-favorites:v1';

function sharedState(initial = []) {
  const data = new Map(initial.length ? [[key, JSON.stringify(initial)]] : []);
  let tail = Promise.resolve();
  return {
    data,
    locks: {
      request(name, action) {
        assert.equal(name, key);
        const pending = tail.then(action);
        tail = pending.catch(() => {});
        return pending;
      },
    },
    saved: () => JSON.parse(data.get(key) || '[]').sort(),
  };
}

function tab(shared, options = {}) {
  const handlers = {};
  const elements = {};
  const flags = { failWrite: false, failRemove: false };
  const button = (favorite = false) => ({
    dataset: {}, disabled: false, textContent: '',
    attributes: {},
    classList: { contains: name => favorite && name === 'favorite-toggle' },
    setAttribute(name, value) { this.attributes[name] = value; },
    focus() { this.focused = true; },
    select() { this.selected = true; },
    hasAttribute() { return false; },
    closest() { return this; },
  });
  for (const id of [
    'favorite-view', 'copy-favorites', 'reset-favorites', 'status',
    'manual-copy', 'storage-status', 'favorite-count', 'no-favorites',
    'clear-styles', 'visible-count', 'no-style-matches',
    'topic-filter', 'group-filter', 'sort-order', 'ranked-photos', 'ranked-grid',
  ]) elements[id] = button();
  elements['topic-filter'].value = '';
  elements['group-filter'].value = '';
  elements['sort-order'].value = '';
  function grid() {
    return {
      children: [],
      appendChild(card) {
        if (card.parentElement) {
          const previous = card.parentElement.children;
          previous.splice(previous.indexOf(card), 1);
        }
        this.children.push(card);
        card.parentElement = this;
      },
    };
  }
  elements['ranked-grid'] = grid();
  const styleFilters = ['landscape', 'portrait', 'unknown'].map(value => ({
    value, checked: false,
  }));
  const cards = (options.cardIds || ['a', 'b']).map(id => {
    const favoriteButton = button(true);
    const card = {
      dataset: {
        photoId: id,
        replyUrl: 'https://example.com/reply',
        imageUrl: `https://example.com/${id}`,
        photoStyle: options.photoStyles?.[id] || (id === 'a' ? 'landscape' : 'portrait'),
        ...(options.ratings?.[id] || {}),
      },
      hidden: false,
      classList: { toggle() {} },
      querySelector: () => favoriteButton,
    };
    favoriteButton.closest = selector => selector === 'article' ? card : favoriteButton;
    return card;
  });
  const home = grid();
  cards.forEach(card => home.appendChild(card));
  const thread = { hidden: false, dataset: { threadId: '0', topicId: '0' }, querySelectorAll: () => home.children };
  const topic = { hidden: false, querySelectorAll: () => [thread] };
  let threads = [thread];
  let topics = [topic];
  cards.forEach(card => { card.closest = () => thread; });
  if (options.splitTopics) {
    threads = cards.map((card, index) => {
      const container = grid();
      container.appendChild(card);
      return {
        hidden: false, dataset: { threadId: String(index), topicId: String(index) },
        querySelectorAll: () => container.children,
      };
    });
    topics = threads.map(thread => ({
      hidden: false, querySelectorAll: () => [thread],
    }));
    cards.forEach((card, index) => { card.closest = () => threads[index]; });
  }
  if (options.emptyTopic) {
    const emptyThread = { hidden: false, dataset: { threadId: 'empty', topicId: 'empty' }, querySelectorAll: () => [] };
    threads.push(emptyThread);
    topics.push({ hidden: false, querySelectorAll: () => [emptyThread] });
  }
  const storage = {
    getItem: name => shared.data.get(name) ?? null,
    setItem(name, value) {
      if (flags.failWrite) throw new Error('Storage full');
      shared.data.set(name, value);
    },
    removeItem(name) {
      if (flags.failRemove) throw new Error('Storage blocked');
      shared.data.delete(name);
    },
  };
  let homeLookups = 0;
  const context = vm.createContext({
    Map: class extends Map {
      get(key) {
        if (cards.includes(key)) homeLookups += 1;
        return super.get(key);
      }
    },
    document: {
      getElementById: id => elements[id],
      querySelectorAll: selector => ({
        'article[data-reply-url]': cards,
        '.gallery-thread': threads,
        '.gallery-topic': topics,
        '.thumbnail img': [],
        '.style-filter': styleFilters,
      })[selector],
      addEventListener: (event, handler) => { handlers[event] = handler; },
    },
    window: {
      localStorage: storage,
      addEventListener: (event, handler) => { handlers[event] = handler; },
    },
    navigator: {
      locks: options.noLocks ? undefined : shared.locks,
      clipboard: { writeText: async () => {
        if (options.clipboardDenied) throw new Error('Clipboard denied');
      } },
    },
  });
  vm.runInContext(script, context);
  const click = target => {
    assert.equal(target.disabled, false, 'Control unexpectedly disabled');
    return handlers.click({ target });
  };
  return {
    flags, elements, cards, thread, topic, topics, threads,
    homeLookups: () => homeLookups,
    favorite: id => click(cards.find(card => card.dataset.photoId === id).querySelector()),
    reset: () => click(elements['reset-favorites']),
    copy: () => click(elements['copy-favorites']),
    viewFavorites: () => click(elements['favorite-view']),
    clearStyles: () => click(elements['clear-styles']),
    filter: value => {
      const input = styleFilters.find(input => input.value === value);
      input.checked = !input.checked;
      return handlers.change({ target: input });
    },
    filterTopic: value => {
      elements['topic-filter'].value = value;
      return handlers.change({ target: elements['topic-filter'] });
    },
    filterGroup: value => {
      elements['group-filter'].value = value;
      return handlers.change({ target: elements['group-filter'] });
    },
    sort: value => {
      elements['sort-order'].value = value;
      return handlers.change({ target: elements['sort-order'] });
    },
    ranked: () => elements['ranked-grid'].children.filter(card => !card.hidden).map(card => card.dataset.photoId),
    synchronize: () => handlers.storage({ key }),
    selected: () => JSON.parse(vm.runInContext('JSON.stringify([...favorites].sort())', context)),
  };
}

test('filter visibility work scales with cards rather than cards times threads', async () => {
  for (const ranking of ['', 'overall']) {
    for (const favorites of [false, true]) {
      const costs = [];
      for (const count of [20, 40]) {
        const a = tab(sharedState(), {
          splitTopics: true, cardIds: Array.from({ length: count }, (_, index) => `photo-${index}`),
        });
        await a.sort(ranking);
        const before = a.homeLookups();
        if (favorites) await a.viewFavorites();
        else await a.filter('unknown');
        costs.push(a.homeLookups() - before);
        assert.ok(a.cards.every(card => card.hidden));
        assert.ok(a.threads.every(thread => thread.hidden));
      }
      assert.ok(costs[1] <= 2.5 * costs[0], `${ranking}/${favorites}: ${costs}`);
    }
  }
});

test('topic selection hides other topics and All topics restores them', async () => {
  const a = tab(sharedState(), { splitTopics: true });
  await a.filterTopic('1');
  assert.deepEqual(a.cards.map(card => card.hidden), [true, false]);
  assert.deepEqual(a.topics.map(topic => topic.hidden), [true, false]);
  assert.equal(a.elements['visible-count'].textContent, '1 of 2 images shown');
  await a.filterTopic('');
  assert.deepEqual(a.cards.map(card => card.hidden), [false, false]);
  assert.deepEqual(a.topics.map(topic => topic.hidden), [false, false]);
});

test('individual prompts can be selected within the same broad topic group', async () => {
  const a = tab(sharedState(), { splitTopics: true });
  a.topics[0].querySelectorAll = () => a.threads;
  a.topics.pop();
  await a.filterTopic('1');
  assert.deepEqual(a.cards.map(card => card.hidden), [true, false]);
  assert.deepEqual(a.threads.map(thread => thread.hidden), [true, false]);
  assert.equal(a.topics[0].hidden, false);
  await a.filterTopic('0');
  assert.deepEqual(a.cards.map(card => card.hidden), [false, true]);
  assert.equal(a.topics[0].hidden, false);
});

test('topic selection intersects styles and favorites without changing copies or saved picks', async () => {
  const shared = sharedState(['a', 'b']);
  const a = tab(shared, { splitTopics: true, clipboardDenied: true });
  await a.viewFavorites();
  await a.filterTopic('1');
  await a.filter('landscape');
  assert.deepEqual(a.cards.map(card => card.hidden), [true, true]);
  assert.equal(a.elements['no-favorites'].hidden, false);
  await a.clearStyles();
  assert.deepEqual(a.cards.map(card => card.hidden), [true, false]);
  await a.copy();
  assert.equal(a.elements['manual-copy'].value, 'https://example.com/a\nhttps://example.com/b');
  await a.filterTopic('0');
  assert.equal(a.elements['manual-copy'].hidden, true);
  assert.deepEqual(a.cards.map(card => card.hidden), [false, true]);
  assert.deepEqual(shared.saved(), ['a', 'b']);
});

test('topics without photos remain visible unless styles or favorites are filtering', async () => {
  const a = tab(sharedState(), { emptyTopic: true });
  await a.filterTopic('empty');
  assert.deepEqual(a.cards.map(card => card.hidden), [true, true]);
  assert.deepEqual(a.topics.map(topic => topic.hidden), [true, false]);
  assert.equal(a.elements['visible-count'].textContent, '0 of 2 images shown');
  await a.filter('landscape');
  assert.deepEqual(a.topics.map(topic => topic.hidden), [true, true]);
  assert.equal(a.elements['no-style-matches'].hidden, false);
  await a.clearStyles();
  assert.deepEqual(a.topics.map(topic => topic.hidden), [true, false]);
});

test('style filters match any selected style and clearing restores the gallery', async () => {
  const a = tab(sharedState());
  await a.filter('landscape');
  assert.deepEqual(a.cards.map(card => card.hidden), [false, true]);
  assert.equal(a.elements['visible-count'].textContent, '1 of 2 images shown');
  await a.filter('portrait');
  assert.deepEqual(a.cards.map(card => card.hidden), [false, false]);
  await a.filter('unknown');
  await a.filter('landscape');
  await a.filter('portrait');
  assert.deepEqual(a.cards.map(card => card.hidden), [true, true]);
  assert.equal(a.thread.hidden, true);
  assert.equal(a.topic.hidden, true);
  assert.equal(a.elements['no-style-matches'].hidden, false);
  await a.clearStyles();
  assert.deepEqual(a.cards.map(card => card.hidden), [false, false]);
  assert.equal(a.thread.hidden, false);
  assert.equal(a.topic.hidden, false);
});

test('style filtering intersects favorites without changing saved picks', async () => {
  const shared = sharedState(['a']);
  const a = tab(shared);
  await a.viewFavorites();
  await a.filter('portrait');
  assert.deepEqual(a.cards.map(card => card.hidden), [true, true]);
  assert.equal(a.elements['no-favorites'].hidden, false);
  assert.match(a.elements['no-favorites'].textContent, /No favorites match/);
  assert.equal(a.elements['no-style-matches'].hidden, true);
  assert.deepEqual(shared.saved(), ['a']);
  await a.clearStyles();
  assert.deepEqual(a.cards.map(card => card.hidden), [false, true]);
});

test('unknown style keeps uncached photos selectable', async () => {
  const a = tab(sharedState(), { photoStyles: { a: 'unknown' } });
  await a.filter('unknown');
  assert.deepEqual(a.cards.map(card => card.hidden), [false, true]);
});

test('score sorting ranks across threads and topics and restores original homes', async () => {
  const a = tab(sharedState(), {
    splitTopics: true,
    ratings: {
      a: { ratingOverall: '7.8', ratingLight: '9' },
      b: { ratingOverall: '8.2', ratingLight: '7' },
    },
  });
  const originalHomes = a.cards.map(card => card.parentElement);
  await a.sort('overall');
  assert.deepEqual(a.ranked(), ['b', 'a']);
  assert.deepEqual(a.topics.map(topic => topic.hidden), [true, true]);
  assert.equal(a.elements['ranked-photos'].hidden, false);
  await a.sort('light');
  assert.deepEqual(a.ranked(), ['a', 'b']);
  await a.sort('');
  assert.equal(a.elements['ranked-photos'].hidden, true);
  assert.deepEqual(a.topics.map(topic => topic.hidden), [false, false]);
  assert.deepEqual(a.cards.map(card => card.parentElement), originalHomes);
  assert.equal(a.elements['ranked-grid'].children.length, 0);
});

test('unrated and invalid scores sort last; score ties use overall then stable ID', async () => {
  for (const raw of [undefined, '', 'NaN', 'Infinity', '0', '11']) {
    const a = tab(sharedState(), {
      ratings: { a: { ratingOverall: raw }, b: { ratingOverall: '5' } },
    });
    await a.sort('overall');
    assert.deepEqual(a.ranked(), ['b', 'a']);
  }
  const a = tab(sharedState(), { ratings: {
    a: { ratingOverall: '6', ratingComposition: '8' },
    b: { ratingOverall: '7', ratingComposition: '8' },
  } });
  await a.sort('composition');
  assert.deepEqual(a.ranked(), ['b', 'a']);
  a.cards[0].dataset.ratingOverall = '7';
  await a.sort('');
  await a.sort('composition');
  assert.deepEqual(a.ranked(), ['a', 'b']);
});

test('ranked topics intersect styles, threads, and favorites without changing copy scope', async () => {
  const shared = sharedState(['a', 'b']);
  const a = tab(shared, {
    splitTopics: true, clipboardDenied: true,
    ratings: { a: { ratingOverall: '7' }, b: { ratingOverall: '8' } },
  });
  await a.sort('overall');
  await a.filterGroup('0');
  assert.deepEqual(a.ranked(), ['a']);
  await a.filter('portrait');
  assert.deepEqual(a.ranked(), []);
  assert.equal(a.elements['no-style-matches'].hidden, false);
  await a.viewFavorites();
  assert.equal(a.elements['no-favorites'].hidden, false);
  await a.clearStyles();
  assert.deepEqual(a.ranked(), ['a']);
  await a.filterTopic('1');
  assert.deepEqual(a.ranked(), []);
  await a.filterGroup('1');
  assert.equal(a.elements['topic-filter'].value, '1');
  assert.deepEqual(a.ranked(), ['b']);
  await a.copy();
  assert.equal(a.elements['manual-copy'].value, 'https://example.com/a\nhttps://example.com/b');
  await a.favorite('b');
  assert.deepEqual(a.ranked(), []);
  assert.deepEqual(shared.saved(), ['a']);
  await a.sort('');
  await a.filterGroup('');
  await a.filterTopic('');
  assert.deepEqual(a.cards.map(card => card.hidden), [false, true]);
});

test('selecting a compatible topic preserves an existing thread intersection', async () => {
  const a = tab(sharedState(), { splitTopics: true });
  a.threads[1].dataset.topicId = '0';
  await a.filterTopic('0');
  await a.filterGroup('0');
  assert.equal(a.elements['topic-filter'].value, '0');
  assert.deepEqual(a.cards.map(card => card.hidden), [false, true]);
  await a.filterGroup('');
  assert.equal(a.elements['topic-filter'].value, '0');
  assert.deepEqual(a.cards.map(card => card.hidden), [false, true]);
  await a.filterGroup('other');
  assert.equal(a.elements['topic-filter'].value, '0');
  assert.deepEqual(a.cards.map(card => card.hidden), [true, true]);
});

test('incompatible topic and thread filters intersect in either selection order', async () => {
  for (const topicFirst of [true, false]) {
    const a = tab(sharedState(), {
      splitTopics: true, ratings: { a: { ratingOverall: '7' }, b: { ratingOverall: '8' } },
    });
    await a.sort('overall');
    if (topicFirst) {
      await a.filterGroup('1');
      await a.filterTopic('0');
    } else {
      await a.filterTopic('0');
      await a.filterGroup('1');
    }
    assert.equal(a.elements['group-filter'].value, '1');
    assert.equal(a.elements['topic-filter'].value, '0');
    assert.deepEqual(a.ranked(), []);
    await a.filterTopic('');
    assert.deepEqual(a.ranked(), ['b']);
  }
});

test('topic groups can include multiple threads in one ranked scope', async () => {
  const a = tab(sharedState(), {
    splitTopics: true,
    ratings: { a: { ratingOverall: '5' }, b: { ratingOverall: '9' } },
  });
  a.threads[1].dataset.topicId = '0';
  await a.filterGroup('0');
  await a.sort('overall');
  assert.deepEqual(a.ranked(), ['b', 'a']);
  await a.filterTopic('0');
  assert.deepEqual(a.ranked(), ['a']);
});

test('concurrent additions preserve both picks and picks absent from both galleries', async () => {
  const shared = sharedState(['absent']);
  const a = tab(shared);
  const b = tab(shared);
  // Neither tab receives storage events before submitting its stale-state edit.
  await Promise.all([a.favorite('a'), b.favorite('b')]);
  assert.deepEqual(shared.saved(), ['a', 'absent', 'b']);
  a.synchronize();
  b.synchronize();
  assert.deepEqual(a.selected(), ['a', 'absent', 'b']);
  assert.deepEqual(b.selected(), ['a', 'absent', 'b']);
});

test('a stale tab cannot resurrect picks removed by another tab reset', async () => {
  const shared = sharedState(['a', 'absent']);
  const a = tab(shared);
  const b = tab(shared);
  await Promise.all([a.reset(), b.favorite('b')]);
  assert.deepEqual(shared.saved(), ['b']);
});

test('a reset ordered after another addition clears that addition too', async () => {
  const shared = sharedState(['a', 'absent']);
  const a = tab(shared);
  const b = tab(shared);
  await Promise.all([b.favorite('b'), a.reset()]);
  assert.deepEqual(shared.saved(), []);
});

test('a stale removal preserves unrelated concurrent additions', async () => {
  const shared = sharedState(['a']);
  const a = tab(shared);
  const b = tab(shared);
  await Promise.all([a.favorite('b'), b.favorite('a')]);
  assert.deepEqual(shared.saved(), ['b']);
});

test('missing coordination never writes an unprotected snapshot', async () => {
  const shared = sharedState(['absent']);
  const a = tab(shared, { noLocks: true });
  assert.match(a.elements['storage-status'].textContent, /Web Locks/);
  await a.favorite('a');
  assert.deepEqual(shared.saved(), ['absent']);
  assert.deepEqual(a.selected(), ['a', 'absent']);
  assert.match(a.elements['storage-status'].textContent, /Could not save/);
});

test('corrupt saved data is not overwritten by a toggle but can be reset', async () => {
  const shared = sharedState();
  shared.data.set(key, '{invalid');
  const a = tab(shared);
  await a.favorite('a');
  assert.equal(shared.data.get(key), '{invalid');
  assert.match(a.elements['storage-status'].textContent, /Could not save/);
  await a.reset();
  assert.equal(shared.data.has(key), false);
  assert.equal(a.elements['storage-status'].textContent, '');
});

test('failed writes and resets remain explicit and can be retried', async () => {
  const shared = sharedState(['absent']);
  const a = tab(shared);
  a.flags.failWrite = true;
  await a.favorite('a');
  assert.deepEqual(shared.saved(), ['absent']);
  assert.deepEqual(a.selected(), ['a', 'absent']);
  assert.match(a.elements['storage-status'].textContent, /Could not save/);
  a.flags.failRemove = true;
  await a.reset();
  assert.match(a.elements.status.textContent, /could not be reset/);
  a.flags.failRemove = false;
  await a.reset();
  assert.deepEqual(shared.saved(), []);
  assert.equal(a.elements.status.textContent, 'Favorites reset.');
});

test('a successful edit retries failed additions without dropping remote picks', async () => {
  const shared = sharedState(['absent']);
  const a = tab(shared);
  a.flags.failWrite = true;
  await a.favorite('a');
  shared.data.set(key, JSON.stringify(['absent', 'remote']));
  a.synchronize();
  assert.deepEqual(a.selected(), ['a', 'absent', 'remote']);
  assert.match(a.elements['storage-status'].textContent, /not saved/);
  a.flags.failWrite = false;
  await a.favorite('b');
  assert.deepEqual(shared.saved(), ['a', 'absent', 'b', 'remote']);
  assert.deepEqual(a.selected(), ['a', 'absent', 'b', 'remote']);
  assert.equal(a.elements['storage-status'].textContent, '');
});

test('a successful edit retries a failed removal instead of restoring it', async () => {
  const shared = sharedState(['a', 'absent']);
  const a = tab(shared);
  a.flags.failWrite = true;
  await a.favorite('a');
  a.flags.failWrite = false;
  await a.favorite('b');
  assert.deepEqual(shared.saved(), ['absent', 'b']);
  assert.deepEqual(a.selected(), ['absent', 'b']);
});

test('a successful edit retries a failed reset before adding the new pick', async () => {
  const shared = sharedState(['a', 'absent']);
  const a = tab(shared);
  a.flags.failRemove = true;
  await a.reset();
  a.flags.failRemove = false;
  await a.favorite('b');
  assert.deepEqual(shared.saved(), ['b']);
  assert.deepEqual(a.selected(), ['b']);
});

test('pending edits stay focusable but ignore more toggle or reset requests', async () => {
  const shared = sharedState(['absent']);
  const a = tab(shared);
  const pending = a.favorite('a');
  const button = a.cards[0].querySelector();
  assert.equal(button.disabled, false);
  assert.equal(button.attributes['aria-disabled'], 'true');
  const ignoredToggle = a.favorite('b');
  const ignoredReset = a.reset();
  await Promise.all([pending, ignoredToggle, ignoredReset]);
  assert.deepEqual(shared.saved(), ['a', 'absent']);
  assert.equal(button.attributes['aria-disabled'], 'false');
});

test('a failed pending save reconciles a remote reset without losing its own intent', async () => {
  const shared = sharedState(['a', 'absent']);
  let grantLock;
  shared.locks.request = (name, action) =>
    new Promise(resolve => { grantLock = resolve; }).then(action);
  const a = tab(shared);
  a.flags.failWrite = true;
  const pending = a.favorite('b');
  shared.data.delete(key);
  a.synchronize();
  grantLock();
  await pending;
  assert.deepEqual(shared.saved(), []);
  assert.deepEqual(a.selected(), ['b']);
  assert.match(a.elements['storage-status'].textContent, /Could not save/);
});

test('passive synchronization preserves an active manual-copy snapshot and instructions', async () => {
  const shared = sharedState(['a']);
  const a = tab(shared, { clipboardDenied: true });
  await a.copy();
  const manual = a.elements['manual-copy'];
  const instructions = a.elements.status.textContent;
  shared.data.set(key, JSON.stringify(['b']));
  a.synchronize();
  assert.deepEqual(a.selected(), ['b']);
  assert.equal(manual.hidden, false);
  assert.equal(manual.value, 'https://example.com/a');
  assert.equal(manual.focused, true);
  assert.equal(manual.selected, true);
  assert.equal(a.elements.status.textContent, instructions);
  await a.favorite('a');
  assert.equal(manual.hidden, true);
  assert.equal(manual.value, '');
});

test('favorite copies distinguish photos in the same reply', async () => {
  const a = tab(sharedState(['a', 'b']), { clipboardDenied: true });
  await a.copy();
  assert.equal(a.elements['manual-copy'].value, 'https://example.com/a\nhttps://example.com/b');
});

test('favorite copies fall back to the reply only when an image URL is missing', async () => {
  const a = tab(sharedState(['a', 'b']), { clipboardDenied: true });
  a.cards[1].dataset.imageUrl = '';
  await a.copy();
  assert.equal(a.elements['manual-copy'].value, 'https://example.com/a\nhttps://example.com/reply');
});
