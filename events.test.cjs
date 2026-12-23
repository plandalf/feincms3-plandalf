const vm = require('node:vm');
const assert = require('node:assert/strict');
const context = {document:{addEventListener(){}}};
vm.runInNewContext(require('node:fs').readFileSync(process.argv[2],'utf8'),context);
const handlers = {};
const doc = {addEventListener(name, fn){ handlers[name] = fn; }};
context.plandalfEvents(doc);
for (const type of ['keydown','wheel','touchmove','pointerdown']) {
    let stopped = false;
    const target = {closest: () => ({addEventListener(name,fn) {
        assert.equal(name,type);
        fn({stopPropagation(){stopped=true;}});
    }})};
    handlers[type]({target,type});
    assert.ok(stopped);
    handlers[type]({target:{closest:()=>null},type});
}
