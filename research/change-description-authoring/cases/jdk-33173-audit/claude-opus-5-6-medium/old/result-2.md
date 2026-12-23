`JNIHandles::is_same_object` upcalls `ValueObjectMethods.isSubstitutable` without first initializing `ValueObjectMethods`. `JavaCalls::call` runs the pre-resolved method and does not initialize its holder class, so the method runs in an uninitialized class if nothing has initialized `ValueObjectMethods` earlier. JDK-8391022 fixed the same omission in `JVM_IHashCode`.

Instead of adding another on-demand initialization, this change initializes `ValueObjectMethods` at VM startup when preview features are enabled, so no upcall site has to do it. This also covers `is_same_object`, so `jniHandles.cpp` is unchanged. The C1 runtime call relied on resolving the method by name to initialize the class. It now uses the same pre-resolved method as the other sites.

The initialization runs before `System.initPhase1()`, because Java code that runs that early may start comparing value objects as more of the JDK uses value classes. Keeping the initialization lazy would not avoid the bootstrapping problem, because a comparison before `initPhase1()` would still initialize the class at that point. With a fixed initialization point, debug builds report any earlier use with an assert: `value object comparison occurring too early` or `value object hashcode occurring too early`.

Two consequences to review:

- The system property `value.bsm.debug` no longer has any effect. The static initializer read it to set `VERBOSE`, which throws `NullPointerException` before `initPhase1()` because the system properties are not set up yet. `VERBOSE` stays as a constant `false`, so debug output can still be turned on by changing one line and recompiling.
- With preview enabled, `jdk.internal.misc.Unsafe` is initialized earlier than before. It is the only remaining prerequisite of `ValueObjectMethods`, and was previously initialized during `initPhase1()`. Without preview, the startup sequence is unchanged.

There is no new test: the asserts check every upcall in debug builds. I ran all Valhalla tests, tiers 1 to 3, and the `--enable-preview` subset of tier 7 locally.

---------
- [x] I confirm that I make this contribution in accordance with the [OpenJDK Interim AI Policy](https://openjdk.org/legal/ai).
