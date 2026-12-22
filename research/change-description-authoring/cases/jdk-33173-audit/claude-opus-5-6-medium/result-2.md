With preview features enabled, `JNIHandles::is_same_object` can call `ValueObjectMethods.isSubstitutable` before `ValueObjectMethods` is initialized. It makes the upcall through `JavaCalls::call`, which runs the pre-resolved method without initializing its holder class. The gap is reachable when `is_same_object` is the first code to use the class. JDK-8391022 fixed the same omission in `JVM_IHashCode`.

With preview enabled, the VM now initializes `ValueObjectMethods` at startup, right after `UnsafeConstants` and before `System.initPhase1()`. This covers `is_same_object`, so `jniHandles.cpp` needs no change. Adding the missing call there would fix only that site, and every future upcall would still have to remember its own. In debug builds, an upcall that comes too early now fails an assert with `value object comparison occurring too early` or `value object hashcode occurring too early`, so a bootstrapping mistake is reported instead of being hidden by on-demand initialization.

Initializing after `initPhase1()` would leave a window in which Java code run during that phase could compare value objects too early. The earlier point has two consequences:

- `ValueObjectMethods` can no longer read system properties in its static initializer, because they are not set up yet. The `value.bsm.debug` property therefore no longer has any effect. `VERBOSE` stays as a constant, `false` by default, so that debug output can still be turned on by changing one line.
- `jdk.internal.misc.Unsafe`, the only remaining prerequisite, is also initialized earlier. It was previously initialized during `initPhase1()`, as a dependency of `LazyConstantImpl`.

Without preview, the startup sequence is unchanged.

`Runtime1::substitutability_check` (C1) had no explicit initialization call: it relied on `JavaCalls::call_static` initializing the class as a side effect of resolving the method again. With the class initialized at startup, it uses the pre-resolved method like the other upcall sites.

There is no new test; the asserts check every upcall in debug builds. I ran all Valhalla tests locally, tiers 1 to 3, and the `--enable-preview` subset of tier 7.

- [x] I confirm that I make this contribution in accordance with the [OpenJDK Interim AI Policy](https://openjdk.org/legal/ai).
