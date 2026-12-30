# Flutter Testing Guidelines

## Directory Structure

```
test/
├── features/           # Feature-specific tests
├── core/               # Core utility tests
└── fakes/              # Shared fake implementations
```

## Test Container

Use `ProviderContainer.test()` (Riverpod 3). It disposes the container when the test ends, so no `createContainer` helper or `addTearDown(container.dispose)` is needed.

```dart
final container = ProviderContainer.test(
  overrides: [
    postRepositoryProvider.overrideWithValue(FakePostRepository()),
  ],
);
```

### Automatic retry in tests

Riverpod 3 retries a failing provider automatically, and `provider.future` stays pending while retries are scheduled. A test that expects an error must disable retry, otherwise it waits for every retry attempt:

```dart
final container = ProviderContainer.test(
  retry: (retryCount, error) => null, // surface the error immediately
  overrides: [/* ... */],
);
```

For widget tests, pass the same callback to `ProviderScope(retry: ...)`.

## 1. Repository Tests

Mock the data source (API client, database) using `mockito`. Test both success and error cases.

```dart
@GenerateNiceMocks([MockSpec<ApiClient>()])
void main() {
  group('PostRepository', () {
    late MockApiClient mockClient;
    late PostRepository repository;

    setUp(() {
      mockClient = MockApiClient();
      repository = PostRepository(mockClient);
    });

    test('fetchPosts returns a list of posts', () async {
      when(mockClient.get('/posts')).thenAnswer(
        (_) async => [{'id': '1', 'title': 'Hello'}],
      );
      final posts = await repository.fetchPosts();
      expect(posts, hasLength(1));
      expect(posts.first.title, 'Hello');
    });

    test('fetchPosts propagates exception on network error', () async {
      when(mockClient.get('/posts')).thenThrow(Exception('Network error'));
      expect(() => repository.fetchPosts(), throwsException);
    });
  });
}
```

Generate mocks after adding `@GenerateNiceMocks`:

```bash
dart run build_runner build
```

## 2. Use Case / Provider Tests

Use `ProviderContainer.test` with repository overrides to test use cases in isolation.

```dart
void main() {
  group('FetchPosts', () {
    test('returns posts from repository', () async {
      final container = ProviderContainer.test(
        overrides: [
          postRepositoryProvider.overrideWithValue(FakePostRepository()),
        ],
      );
      final posts = await container.read(fetchPostsProvider.future);
      expect(posts, isNotEmpty);
    });

    test('exposes error state when repository throws', () async {
      final container = ProviderContainer.test(
        retry: (retryCount, error) => null,
        overrides: [
          postRepositoryProvider.overrideWithValue(FailingPostRepository()),
        ],
      );
      // Reading a failed provider rethrows the error wrapped in a
      // ProviderException; the original error is in `exception`.
      await expectLater(
        container.read(fetchPostsProvider.future),
        throwsA(
          isA<ProviderException>().having(
            (e) => e.exception,
            'exception',
            isA<Exception>(),
          ),
        ),
      );
      // AsyncValue still exposes the original error.
      expect(container.read(fetchPostsProvider).error, isA<Exception>());
    });
  });
}
```

## 3. Controller / Notifier Tests

Test state transitions by reading the notifier and the state from the container.

```dart
void main() {
  test('PostController.save updates state correctly', () async {
    final container = ProviderContainer.test(
      overrides: [
        postRepositoryProvider.overrideWithValue(FakePostRepository()),
      ],
    );

    // Keep the auto-disposed controller alive for the duration of the test.
    final subscription = container.listen(postControllerProvider, (_, __) {});

    await container
        .read(postControllerProvider.notifier)
        .save(Post(title: 'Test', body: 'Body'));

    final state = subscription.read();
    expect(state.isSuccess, isTrue);
    expect(state.isSaving, isFalse);
  });
}
```

> An auto-disposed notifier with no listener can be disposed during an `await`. Because notifier methods return early when `ref.mounted` is false, a test that only uses `container.read` may see the state unchanged. Listen to the provider for the duration of the test.

## 4. Widget Tests

Use `ProviderScope` with overrides to inject fake dependencies.
Prefer overriding repositories or external dependencies consumed by providers.

```dart
void main() {
  testWidgets('PostListPage shows loading indicator initially', (tester) async {
    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          postRepositoryProvider.overrideWithValue(DelayedPostRepository()),
        ],
        child: const MaterialApp(home: PostListPage()),
      ),
    );

    expect(find.byType(CircularProgressIndicator), findsOneWidget);

    // Let the delayed fetch finish so no timer is pending when the test ends.
    await tester.pumpAndSettle(const Duration(seconds: 1));
  });

  testWidgets('PostListPage shows list when data loads', (tester) async {
    await tester.pumpWidget(
      ProviderScope(
        overrides: [
          postRepositoryProvider.overrideWithValue(FakePostRepository()),
        ],
        child: const MaterialApp(home: PostListPage()),
      ),
    );

    await tester.pumpAndSettle();
    expect(find.text('Fake Post'), findsOneWidget);
  });

  testWidgets('PostListPage shows retry action on error', (tester) async {
    await tester.pumpWidget(
      ProviderScope(
        retry: (retryCount, error) => null,
        overrides: [
          postRepositoryProvider.overrideWithValue(FailingPostRepository()),
        ],
        child: const MaterialApp(home: PostListPage()),
      ),
    );

    await tester.pumpAndSettle();
    expect(find.text('Retry'), findsOneWidget);
  });
}
```

To replace a class-based generated provider (`@riverpod class ...`) directly:

- `provider.overrideWith(FakeNotifier.new)` replaces the whole notifier.
- `provider.overrideWithBuild((ref, notifier) => initialState)` replaces only `build` and keeps the notifier's methods.

## 5. Fake Implementations

Prefer `Fake` classes over `Mock` for simple predictable behavior:

```dart
class FakePostRepository implements PostRepository {
  final _posts = [Post(id: '1', title: 'Fake Post', body: 'Body')];

  @override
  Future<List<Post>> fetchPosts() async => _posts;

  @override
  Future<Post> fetchPost(String id) async =>
      _posts.firstWhere((p) => p.id == id);

  @override
  Future<void> createPost(Post post) async => _posts.add(post);

  @override
  Future<void> deletePost(String id) async =>
      _posts.removeWhere((p) => p.id == id);
}

class FailingPostRepository implements PostRepository {
  @override
  Future<List<Post>> fetchPosts() async => throw Exception('Network error');

  @override
  Future<Post> fetchPost(String id) async => throw Exception('Network error');

  @override
  Future<void> createPost(Post post) async => throw Exception('Network error');

  @override
  Future<void> deletePost(String id) async => throw Exception('Network error');
}

class DelayedPostRepository implements PostRepository {
  @override
  Future<List<Post>> fetchPosts() async {
    await Future<void>.delayed(const Duration(seconds: 1));
    return <Post>[];
  }

  @override
  Future<Post> fetchPost(String id) async =>
      throw UnimplementedError();

  @override
  Future<void> createPost(Post post) async {}

  @override
  Future<void> deletePost(String id) async {}
}
```

## Best Practices

- **Every external dependency must be overridden.** Never let a test call a real API or database.
- **Use `ProviderContainer.test()`** so the container is disposed automatically.
- **Disable retry in tests that expect an error** (`retry: (_, __) => null`).
- **Group tests by class:** `group('PostRepository', () { ... })`.
- **Describe behavior, not implementation:** `test('returns empty list when no posts exist', ...)`.
- **Test both success and error paths** for every async operation.
- **Widget tests use `ProviderScope` overrides**, not `ProviderContainer`.
