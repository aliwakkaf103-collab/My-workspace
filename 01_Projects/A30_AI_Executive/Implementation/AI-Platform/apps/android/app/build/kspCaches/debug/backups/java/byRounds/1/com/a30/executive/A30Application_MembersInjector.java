package com.a30.executive;

import androidx.hilt.work.HiltWorkerFactory;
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
public final class A30Application_MembersInjector implements MembersInjector<A30Application> {
  private final Provider<HiltWorkerFactory> workerFactoryProvider;

  private A30Application_MembersInjector(Provider<HiltWorkerFactory> workerFactoryProvider) {
    this.workerFactoryProvider = workerFactoryProvider;
  }

  @Override
  public void injectMembers(A30Application instance) {
    injectWorkerFactory(instance, workerFactoryProvider.get());
  }

  public static MembersInjector<A30Application> create(
      Provider<HiltWorkerFactory> workerFactoryProvider) {
    return new A30Application_MembersInjector(workerFactoryProvider);
  }

  @InjectedFieldSignature("com.a30.executive.A30Application.workerFactory")
  public static void injectWorkerFactory(A30Application instance, HiltWorkerFactory workerFactory) {
    instance.workerFactory = workerFactory;
  }
}
