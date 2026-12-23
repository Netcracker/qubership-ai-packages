`JNIHandles::is_same_object` upcalls `ValueObjectMethods.isSubstitutable` through `JavaCalls::call` without initializing `ValueObjectMethods`, and `JavaCalls::call` does not initialize the holder class either. The upcall can therefore run on an uninitialized class if nothing else has initialized it first.

With preview features enabled, `ValueObjectMethods` is now initialized at startup, right after `UnsafeConstants` and before `System.initPhase1()`. `is_same_object` then needs no initialization call of its own, and the existing on-demand calls are removed. `Universe::is_substitutable_method()` and `Universe::value_object_hash_code_method()` assert that the class is initialized, and C1 now gets the method through that accessor too, so debug builds check every upcall.

Adding one more on-demand call, or initializing the class after `initPhase1()`, would leave comparisons that run too early during bootstrapping harder to find. With early initialization and the asserts, they fail reliably.

Early initialization has two consequences:

- `jdk.internal.misc.Unsafe`, the only prerequisite of `ValueObjectMethods`, is also initialized earlier than before. The startup sequence without preview is unchanged.
- The static initializer can no longer read the `value.bsm.debug` system property, because system properties are not set up yet. `VERBOSE` is now the constant `false`, so `-Dvalue.bsm.debug` no longer turns on debug output. The flag stays so that you can enable the output by changing one line and rebuilding.

There is no new test because the asserts cover the upcalls. I ran all Valhalla tests locally, tiers 1 to 3, and the `--enable-preview` subset of tier 7.

- [x] I confirm that I make this contribution in accordance with the [OpenJDK Interim AI Policy](https://openjdk.org/legal/ai).
