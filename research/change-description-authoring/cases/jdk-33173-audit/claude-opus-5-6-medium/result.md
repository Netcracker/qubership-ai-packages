`JNIHandles::is_same_object` upcalls `ValueObjectMethods.isSubstitutable` without first initializing `ValueObjectMethods`. `JavaCalls::call` runs the pre-resolved method and does not initialize its holder class, so the method runs in an uninitialized class if `is_same_object` is the first to use it. JDK-8391022 fixed the same omission in `JVM_IHashCode`.

With preview enabled, the VM now initializes `ValueObjectMethods` at startup, before `System.initPhase1()`. This covers `is_same_object` without a change to `jniHandles.cpp`, and the other upcall sites no longer need their own initialization. An upcall that comes before the initialization now fails an assert in debug builds, with `value object comparison occurring too early` or `value object hashcode occurring too early`. Adding only the missing call to `is_same_object` would fix this site, but the next upcall added without one would go unnoticed. Initializing the class after `initPhase1()` would be too late for any Java code that compares value objects during that phase.

Two consequences of the early initialization:

- `Unsafe`, the only remaining prerequisite of `ValueObjectMethods`, is now initialized before `initPhase1()` instead of during it. Without preview, the startup sequence is unchanged.
- The system property `value.bsm.debug` no longer has any effect, because system properties are not set up before `initPhase1()`. `VERBOSE` stays as a constant, so debug output can still be turned on by changing one line and recompiling.

`Runtime1::substitutability_check` in C1 relied on `JavaCalls::call_static` to initialize the class as a side effect of resolving the method again. It now uses the pre-resolved method like the other sites, so the assert covers it too.

There is no new test: the asserts check every upcall in debug builds. I ran all Valhalla tests, tiers 1 to 3, and the `--enable-preview` subset of tier 7 locally.

---------
- [x] I confirm that I make this contribution in accordance with the [OpenJDK Interim AI Policy](https://openjdk.org/legal/ai).
