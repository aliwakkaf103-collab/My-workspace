package com.a30.executive;

import com.a30.executive.data.local.PreferencesStore;
import com.a30.executive.data.remote.A30ApiService;
import com.a30.executive.data.security.TokenStore;
import com.a30.executive.shizuku.ShizukuAdapter;
import dagger.MembersInjector;
import dagger.internal.DaggerGenerated;
import dagger.internal.InjectedFieldSignature;
import dagger.internal.Provider;
import dagger.internal.QualifierMetadata;
import javax.annotation.processing.Generated;

@QualifierMetadata
@DaggerGenerated
@Generated(
    value = "dagger.internal.codegen.ComponentProcessor",
    comments = "https://dagger.dev"
)
@SuppressWarnings({
    "unchecked",
    "rawtypes",
    "KotlinInternal",
    "KotlinInternalInJava",
    "cast",
    "deprecation",
    "nullness:initialization.field.uninitialized"
})
public final class MainActivity_MembersInjector implements MembersInjector<MainActivity> {
  private final Provider<A30ApiService> apiProvider;

  private final Provider<TokenStore> tokenStoreProvider;

  private final Provider<PreferencesStore> prefsProvider;

  private final Provider<ShizukuAdapter> shizukuProvider;

  private MainActivity_MembersInjector(Provider<A30ApiService> apiProvider,
      Provider<TokenStore> tokenStoreProvider, Provider<PreferencesStore> prefsProvider,
      Provider<ShizukuAdapter> shizukuProvider) {
    this.apiProvider = apiProvider;
    this.tokenStoreProvider = tokenStoreProvider;
    this.prefsProvider = prefsProvider;
    this.shizukuProvider = shizukuProvider;
  }

  @Override
  public void injectMembers(MainActivity instance) {
    injectApi(instance, apiProvider.get());
    injectTokenStore(instance, tokenStoreProvider.get());
    injectPrefs(instance, prefsProvider.get());
    injectShizuku(instance, shizukuProvider.get());
  }

  public static MembersInjector<MainActivity> create(Provider<A30ApiService> apiProvider,
      Provider<TokenStore> tokenStoreProvider, Provider<PreferencesStore> prefsProvider,
      Provider<ShizukuAdapter> shizukuProvider) {
    return new MainActivity_MembersInjector(apiProvider, tokenStoreProvider, prefsProvider, shizukuProvider);
  }

  @InjectedFieldSignature("com.a30.executive.MainActivity.api")
  public static void injectApi(MainActivity instance, A30ApiService api) {
    instance.api = api;
  }

  @InjectedFieldSignature("com.a30.executive.MainActivity.tokenStore")
  public static void injectTokenStore(MainActivity instance, TokenStore tokenStore) {
    instance.tokenStore = tokenStore;
  }

  @InjectedFieldSignature("com.a30.executive.MainActivity.prefs")
  public static void injectPrefs(MainActivity instance, PreferencesStore prefs) {
    instance.prefs = prefs;
  }

  @InjectedFieldSignature("com.a30.executive.MainActivity.shizuku")
  public static void injectShizuku(MainActivity instance, ShizukuAdapter shizuku) {
    instance.shizuku = shizuku;
  }
}
