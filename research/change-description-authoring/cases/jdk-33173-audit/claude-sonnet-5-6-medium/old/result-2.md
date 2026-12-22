With preview features enabled, `JNIHandles::is_same_object` upcalls `ValueObjectMethods.isSubstitutable` through `JavaCalls::call` without first initializing `ValueObjectMethods`, and `JavaCalls::call` does not initialize the holder of a pre-resolved method. The upcall can therefore run in an uninitialized class if nothing else has initialized it yet.

Rather than add one more on-demand initialization in `jniHandles.cpp`, this change initializes `ValueObjectMethods` at startup when preview is enabled, before `System.initPhase1()`, and removes the on-demand calls. A lazy initialization that happens before `initPhase1()` has the same bootstrapping problem as an eager one. With eager initialization, the new asserts in the `Universe` method accessors fail reliably on any use that comes too early. `Runtime1::substitutability_check` now takes its method from `Universe::is_substitutable_method()`, so the C1 upcall is checked too.

The system properties are not set up that early, so `VERBOSE` can no longer come from `value.bsm.debug`, and the property is no longer read. `VERBOSE` stays as a constant `false`, so that debug output can be turned on by editing one line. This also moves the initialization of `jdk.internal.misc.Unsafe`, the class's only remaining prerequisite, from during `initPhase1()` to before it. The startup sequence without preview is unchanged.

There is no new test, because the asserts check every upcall in debug builds. I ran all Valhalla tests locally, tiers 1–3, and the `--enable-preview` subset of tier 7.

- [x] I confirm that I make this contribution in accordance with the [OpenJDK Interim AI Policy](https://openjdk.org/legal/ai).
