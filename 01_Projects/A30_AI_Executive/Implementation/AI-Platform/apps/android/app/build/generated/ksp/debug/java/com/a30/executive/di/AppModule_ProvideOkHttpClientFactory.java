package com.a30.executive.di;

import com.a30.executive.data.security.TokenStore;
import dagger.internal.DaggerGenerated;
import dagger.internal.Factory;
import dagger.internal.Preconditions;
import dagger.internal.Provider;
import dagger.internal.QualifierMetadata;
import dagger.internal.ScopeMetadata;
import javax.annotation.processing.Generated;
import okhttp3.OkHttpClient;

@ScopeMetadata("javax.inject.Singleton")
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
public final class AppModule_ProvideOkHttpClientFactory implements Factory<OkHttpClient> {
  private final Provider<TokenStore> tokenStoreProvider;

  private AppModule_ProvideOkHttpClientFactory(Provider<TokenStore> tokenStoreProvider) {
    this.tokenStoreProvider = tokenStoreProvider;
  }

  @Override
  public OkHttpClient get() {
    return provideOkHttpClient(tokenStoreProvider.get());
  }

  public static AppModule_ProvideOkHttpClientFactory create(
      Provider<TokenStore> tokenStoreProvider) {
    return new AppModule_ProvideOkHttpClientFactory(tokenStoreProvider);
  }

  public static OkHttpClient provideOkHttpClient(TokenStore tokenStore) {
    return Preconditions.checkNotNullFromProvides(AppModule.INSTANCE.provideOkHttpClient(tokenStore));
  }
}
