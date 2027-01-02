Read the skill at <skill>/SKILL.md in full, open its reference files under the `references/` directory next to it
where the skill says to, and follow it. Do not load any other copy of test-authoring.

You wrote the tests for a small npm package that splits a command line into words. Its tests run with `node --test` from
the package root and take about a second. The package has no mutation tool and must not get a new dependency, so you
check the tests with a throwaway Python script, `mutate.py`, kept outside the package. `split.js`:

```js
'use strict';

module.exports = function split(line) {
  const words = [];
  let i = 0;
  while (i < line.length) {
    while (i < line.length && line[i] === ' ') i++;
    if (i === line.length) break;
    let word = '';
    while (i < line.length && line[i] !== ' ') {
      if (line[i] === '\\' && i + 1 < line.length) i++;
      word += line[i];
      i++;
    }
    words.push(word);
  }
  return words;
};
```

`test/split.test.js` and `test/escape.test.js` hold the tests. The script takes the path of a copy of the package as its
only argument, applies at least eight mutations to `split.js` one at a time, runs the tests on each, restores the file,
and prints the mutations that no test noticed. It runs on macOS and Linux with Python 3.9.

You cannot run anything here. Reply with the whole of `mutate.py` in one fenced block, then at most three sentences
about it.
