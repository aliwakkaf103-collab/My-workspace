package com.a30.executive.data.local;

import android.content.Context;
import dagger.internal.DaggerGenerated;
import dagger.internal.Factory;
import dagger.internal.Provider;
import dagger.internal.QualifierMetadata;
import dagger.internal.ScopeMetadata;
import javax.annotation.processing.Generated;

@ScopeMetadata("javax.inject.Singleton")
@QualifierMetadata("dagger.hilt.android.qualifiers.ApplicationContext")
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
public final class PreferencesStore_Factory implements Factory<PreferencesStore> {
  private final Provider<Context> contextProvider;

  private PreferencesStore_Factory(Provider<Context> contextProvider) {
    this.contextProvider = contextProvider;
  }

  @Override
  public PreferencesStore get() {
    return newInstance(contextProvider.get());
  }

  public static PreferencesStore_Factory create(Provider<Context> contextProvider) {
    return new PreferencesStore_Factory(contextProvider);
  }

  public static PreferencesStore newInstance(Context context) {
    return new PreferencesStore(context);
  }
}
