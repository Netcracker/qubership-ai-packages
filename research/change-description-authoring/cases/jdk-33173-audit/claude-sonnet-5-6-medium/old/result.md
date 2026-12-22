`JNIHandles::is_same_object` upcalls `ValueObjectMethods.isSubstitutable` through `JavaCalls::call`, which does not initialize the method's holder class, and `is_same_object` does not initialize it either. With preview features enabled, a JNI caller can therefore reach the upcall before `ValueObjectMethods` is initialized.

With preview enabled, `ValueObjectMethods` is now initialized at startup, after `UnsafeConstants` and before `System.initPhase1()`, instead of on demand at individual upcall sites. This also covers `is_same_object`, and debug builds now assert that the class is initialized wherever `Universe` hands out its methods. C1's `Runtime1::substitutability_check` now gets its method from `Universe` too, so the assert covers it. Without preview, the startup sequence is unchanged.

Initializing this early has two consequences:

- `jdk.internal.misc.Unsafe`, the only prerequisite of `ValueObjectMethods`, is also initialized earlier than before.
- The static initializer can no longer read the `value.bsm.debug` property, because system properties are not set up before `initPhase1()` and the read threw `NullPointerException`. `VERBOSE` is now the constant `false`. It stays in the code so that debug output can be turned on by changing one line and recompiling.

Initializing right after `initPhase1()` would avoid the property problem, but Java code that runs earlier could come to compare value objects as more of the JDK uses value classes. With initialization before `initPhase1()`, the asserts make such a bootstrapping bug fail reliably in debug builds.

There is no new test, since the new asserts check the upcalls in debug builds. All Valhalla tests, tiers 1 to 3, and the `--enable-preview` subset of tier 7 were run locally.

- [x] I confirm that I make this contribution in accordance with the [OpenJDK Interim AI Policy](https://openjdk.org/legal/ai).
