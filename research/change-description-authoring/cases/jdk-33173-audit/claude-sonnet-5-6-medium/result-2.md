`JNIHandles::is_same_object` upcalls `ValueObjectMethods.isSubstitutable` through `JavaCalls::call`, which does not initialize the holder class, and nothing on this path initializes it first. The upcall can therefore run on an uninitialized class if it is the first use of `ValueObjectMethods`.

With preview features enabled, `ValueObjectMethods` is now initialized at startup, before `System.initPhase1()`, so `jniHandles.cpp` needs no change. The per-upcall initialization calls are gone, and debug builds instead assert that the class is initialized whenever `Universe` returns one of its methods. Adding one more call in `is_same_object` would leave every future upcall able to miss it in the same way.

Initializing right after `initPhase1()` was also considered. Java code that runs earlier could start comparing value objects as more of the JDK uses value classes, and eager initialization with the asserts exposes such bootstrapping bugs reliably.

Running this early has two consequences:

- `jdk.internal.misc.Unsafe`, the class's only prerequisite, is also initialized earlier than before when preview is enabled.
- The static initializer can no longer read system properties, so `value.bsm.debug` has no effect. `VERBOSE` is now the constant `false`; to get debug output, change it to `true` and recompile.

There is no new test because the asserts check every upcall in debug builds. Run locally: all Valhalla tests, tiers 1–3, and the `--enable-preview` subset of tier 7.

- [x] I confirm that I make this contribution in accordance with the [OpenJDK Interim AI Policy](https://openjdk.org/legal/ai).
