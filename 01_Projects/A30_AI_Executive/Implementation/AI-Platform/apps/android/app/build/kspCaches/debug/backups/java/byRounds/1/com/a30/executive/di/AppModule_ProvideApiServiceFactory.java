package com.a30.executive.di;

import com.a30.executive.data.remote.A30ApiService;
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
public final class AppModule_ProvideApiServiceFactory implements Factory<A30ApiService> {
  private final Provider<OkHttpClient> clientProvider;

  private AppModule_ProvideApiServiceFactory(Provider<OkHttpClient> clientProvider) {
    this.clientProvider = clientProvider;
  }

  @Override
  public A30ApiService get() {
    return provideApiService(clientProvider.get());
  }

  public static AppModule_ProvideApiServiceFactory create(Provider<OkHttpClient> clientProvider) {
    return new AppModule_ProvideApiServiceFactory(clientProvider);
  }

  public static A30ApiService provideApiService(OkHttpClient client) {
    return Preconditions.checkNotNullFromProvides(AppModule.INSTANCE.provideApiService(client));
  }
}
