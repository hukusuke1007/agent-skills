# Riverpod Implementation Guidelines

This guide targets **Riverpod 3.x** with code generation (`riverpod_annotation` / `riverpod_generator` 4.x). If the project is still on Riverpod 2.x, follow the [3.0 migration guide](https://riverpod.dev/docs/3.0_migration) before using the v3-only APIs in section 7.

## 1. Provider Scope

### Persistent (`@Riverpod(keepAlive: true)`)

Use for state that must survive for the entire app lifetime:

- Repositories (data source access)
- Stateless command providers (action entry points)
- Authentication state
- Global app settings
- Shared caches

```dart
@Riverpod(keepAlive: true)
UserRepository userRepository(Ref ref) => UserRepository(ApiClient());
```

### Auto-disposed (`@riverpod`)

Use for state scoped to a screen or a short-lived operation:

- Screen-specific state
- Form state
- UI controllers
- Async fetchers tied to UI lifecycle

```dart
@riverpod
class PostController extends _$PostController {
  @override
  PostState build() => PostState.initial();
}
```

## 2. Naming Conventions

| Type             | Class suffix | Generated provider name  |
| ---------------- | ------------ | ------------------------ |
| State controller | `Controller` | `postControllerProvider` |
| Repository       | `Repository` | `postRepositoryProvider` |
| Async fetcher    | `VerbNoun`   | `fetchPostsProvider`     |

> `riverpod_generator` strips a trailing `Notifier` from class names by default (`class TodoNotifier` → `todoProvider`). This skill uses the `Controller` suffix, which is kept as is. The pattern is configurable with the `provider_name_strip_pattern` build option.

## 3. State Patterns

### Async data

```dart
@riverpod
class FetchPosts extends _$FetchPosts {
  @override
  Future<List<Post>> build() =>
      ref.watch(postRepositoryProvider).fetchPosts();

  Future<void> refresh() async {
    state = const AsyncValue.loading();
    final next = await AsyncValue.guard(
      () => ref.read(postRepositoryProvider).fetchPosts(),
    );
    if (!ref.mounted) return;
    state = next;
  }
}

// Consuming in UI
final postsAsync = ref.watch(fetchPostsProvider);
postsAsync.when(
  data: (posts) => ListView.builder(/* ... */),
  loading: () => const CircularProgressIndicator(),
  error: (e, _) => Text('Error: $e'),
);
```

### Synchronous state (local storage integration)

```dart
@riverpod
class ThemeModeController extends _$ThemeModeController {
  @override
  ThemeMode build() {
    final prefs = ref.watch(sharedPreferencesProvider);
    return ThemeMode.values.byName(
      prefs.getString('themeMode') ?? 'system',
    );
  }

  void setThemeMode(ThemeMode mode) {
    state = mode;
    ref.read(sharedPreferencesProvider).setString('themeMode', mode.name);
  }
}
```

## 4. Error Handling

```dart
// Using AsyncValue.guard
Future<void> refresh() async {
  state = const AsyncValue.loading();
  final next = await AsyncValue.guard(
    () => ref.read(postRepositoryProvider).fetchPosts(),
  );
  if (!ref.mounted) return;
  state = next;
}

// Manual try/catch
Future<void> save(Post post) async {
  try {
    state = state.copyWith(isSaving: true);
    await ref.read(postRepositoryProvider).createPost(post);
    if (!ref.mounted) return;
    state = state.copyWith(isSaving: false, isSuccess: true);
  } on Exception catch (e) {
    if (!ref.mounted) return;
    state = state.copyWith(isSaving: false, errorMessage: e.toString());
  }
}
```

## 5. Cache Invalidation

```dart
// Invalidate one provider
ref.invalidate(fetchPostsProvider);

// Invalidate multiple providers
ref
  ..invalidate(fetchPostsProvider)
  ..invalidate(fetchUserProvider);

// Update existing cache without refetching
state = state.whenData((list) => [...list, newItem]);
```

## 6. `ref.watch` vs `ref.read`

This is the most common source of bugs. Follow this rule strictly:

| Location                              | Method        | Reason                                  |
| ------------------------------------- | ------------- | --------------------------------------- |
| `build()` method (widget or provider) | `ref.watch()` | Subscribes; rebuilds when state changes |
| Event handler / callback              | `ref.read()`  | One-time read; does not subscribe       |

```dart
// CORRECT
@override
Widget build(BuildContext context, WidgetRef ref) {
  final posts = ref.watch(fetchPostsProvider); // ✓ reactive
  return ListView(/* ... */);
}

void onAddPressed(WidgetRef ref) {
  ref.read(postControllerProvider.notifier).save(post); // ✓ one-time action
}

// INCORRECT
@override
Widget build(BuildContext context, WidgetRef ref) {
  final posts = ref.read(fetchPostsProvider); // ✗ will not react to changes
  return ListView(/* ... */);
}
```

To call a notifier method, read the notifier inside the callback: `ref.read(postControllerProvider.notifier).save(post)`. Do not cache the notifier in a variable across rebuilds.

## 7. Riverpod 3 Behavior to Account For

### Automatic retry

A provider whose `build` throws is retried automatically (up to 10 times with backoff by default). While retries are pending the provider reports loading, so `await ref.read(provider.future)` does not complete with the error until retries are exhausted. `Error`s and `ProviderException`s are not retried.

```dart
// Disable globally
runApp(
  ProviderScope(
    retry: (retryCount, error) => null,
    child: const MyApp(),
  ),
);

// Customize per provider
Duration? noRetryOnValidation(int retryCount, Object error) {
  if (error is AppException) return null; // do not retry
  if (retryCount >= 3) return null;
  return Duration(milliseconds: 200 * (retryCount + 1));
}

@Riverpod(retry: noRetryOnValidation)
class FetchPosts extends _$FetchPosts {
  @override
  Future<List<Post>> build() =>
      ref.watch(postRepositoryProvider).fetchPosts();
}
```

Decide the retry policy on purpose: keep it for idempotent reads over the network, disable it for providers whose failure is not transient (validation, permission, not found).

### `ref.mounted` after async gaps

A notifier can be disposed while an `await` is pending. Check `ref.mounted` before assigning `state` after every `await` (see sections 3 and 4). Setting `state` on a disposed notifier throws.

### `ProviderException`

When reading a provider that failed (`ref.watch(failingProvider)` inside another provider, `ref.read(provider.future)`, `.requireValue`), the error is rethrown wrapped in a `ProviderException`. The original error is in `e.exception`.

```dart
try {
  await ref.read(fetchPostsProvider.future);
} on ProviderException catch (e) {
  if (e.exception is NotFoundException) {
    // handle
  }
}
```

`AsyncValue.error`, `ref.listen(..., onError:)`, and `ProviderObserver` still receive the original error, so UI code using `postsAsync.when(error: ...)` needs no change. Exceptions thrown by plain methods (a use case's `call`, a notifier method) are not wrapped.

### Listeners pause when the widget is not visible

`ref.watch` / `ref.listen` inside a widget are paused while the widget is not visible (based on `TickerMode`), for example a page covered by another route. Do not rely on an off-screen page's listener to run side effects; put such logic in a provider instead.

### Mutations (experimental)

`Mutation` (from `package:riverpod/experimental/mutation.dart`) tracks the pending / error / success state of a side effect for the UI. It is still experimental, so this skill keeps using controllers with explicit state (`PostController`) or local hook state for submit flows. Adopt mutations only when the project has agreed to use experimental APIs.

## 8. Code Generation Setup

```yaml
# pubspec.yaml — versions checked 2026-12; confirm the latest on pub.dev
environment:
  sdk: ^3.12.0
  flutter: ">=3.47.0"

dependencies:
  flutter:
    sdk: flutter
  material_ui: ^1.0.0
  cupertino_ui: ^1.0.0 # only if Cupertino widgets are used
  hooks_riverpod: ^3.5.0 # re-exports flutter_riverpod
  flutter_hooks: ^0.21.4
  riverpod_annotation: ^4.0.8

dev_dependencies:
  build_runner:
  riverpod_generator: ^4.0.10
```

Enable `riverpod_lint` as an analyzer plugin in `analysis_options.yaml` (next to `pubspec.yaml`):

```yaml
plugins:
  riverpod_lint: ^3.2.0
```

Every file using `@riverpod` or `@Riverpod` must include the `part` directive:

```dart
part 'my_provider.g.dart';
```

```bash
dart run build_runner build   # one-time
dart run build_runner watch   # continuous
```

## 9. Best Practices

- **Default rule:** Use `@riverpod` for screen-scoped/stateful providers, and `@Riverpod(keepAlive: true)` for repositories plus stateless command providers.
- **Split providers** to minimize rebuild scope; one provider per piece of state.
- **Avoid circular dependencies** between providers.
- **Use `ref.invalidate()`** after mutations to keep dependent providers consistent.
- **Check `ref.mounted`** after every `await` in a notifier before writing `state`.
- **Choose the retry policy explicitly** for providers that can fail for non-transient reasons.

## Official Documentation

- Getting started: [https://riverpod.dev/docs/introduction/getting_started](https://riverpod.dev/docs/introduction/getting_started)
- What's new in 3.0: [https://riverpod.dev/docs/whats_new](https://riverpod.dev/docs/whats_new)
- Migrating from 2.0 to 3.0: [https://riverpod.dev/docs/3.0_migration](https://riverpod.dev/docs/3.0_migration)
