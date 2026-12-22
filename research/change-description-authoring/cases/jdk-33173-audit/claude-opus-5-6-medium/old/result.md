`JNIHandles::is_same_object` calls `ValueObjectMethods.isSubstitutable` through `JavaCalls::call`, which runs an already resolved method without initializing its holder class. `InterpreterRuntime::is_substitutable` initialized `ValueObjectMethods` before the same call, but `is_same_object` did not. The method could therefore run in an uninitialized class if a JNI comparison was the first use of `ValueObjectMethods`. JDK-8391022 fixed the same omission in `JVM_IHashCode`.

With preview features enabled, the VM now initializes `ValueObjectMethods` at startup, right after `UnsafeConstants` and before `System.initPhase1()`. No upcall site has to initialize the class on demand, so `is_same_object` needs no change of its own. Adding the missing call there would have fixed only this site and left every future upcall open to the same mistake. Initializing after `initPhase1()` would leave a window in which Java code run by that phase could compare value objects too early.

An upcall that comes before the initialization now fails reliably in debug builds, with `value object comparison occurring too early` or `value object hashcode occurring too early`. On-demand initialization would hide such a bootstrapping bug. The C1 slow path (`Runtime1::substitutability_check`) used `JavaCalls::call_static`, which initialized the class as a side effect of resolving the method again. It now gets the method from `Universe` like the other sites, so the assert covers it too.

Two effects of the earlier initialization to check in review:

- `jdk.internal.misc.Unsafe`, the only class `ValueObjectMethods` depends on at this point, is now initialized before `initPhase1()` instead of during it. Without preview features, the startup sequence is unchanged.
- The system property `value.bsm.debug` no longer has any effect, because system properties are not set up that early. `VERBOSE` stays as a constant, so debug output can still be turned on by changing one line and recompiling.

There is no new test for the JNI path; the change relies on the asserts, which check every upcall in debug builds. I ran all Valhalla tests, tiers 1 to 3, and the `--enable-preview` subset of tier 7 locally.

- [x] I confirm that I make this contribution in accordance with the [OpenJDK Interim AI Policy](https://openjdk.org/legal/ai).
