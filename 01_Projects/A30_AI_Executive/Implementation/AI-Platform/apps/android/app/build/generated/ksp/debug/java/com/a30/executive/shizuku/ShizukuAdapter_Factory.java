package com.a30.executive.shizuku;

import dagger.internal.DaggerGenerated;
import dagger.internal.Factory;
import dagger.internal.QualifierMetadata;
import dagger.internal.ScopeMetadata;
import javax.annotation.processing.Generated;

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
public final class ShizukuAdapter_Factory implements Factory<ShizukuAdapter> {
  @Override
  public ShizukuAdapter get() {
    return newInstance();
  }

  public static ShizukuAdapter_Factory create() {
    return InstanceHolder.INSTANCE;
  }

  public static ShizukuAdapter newInstance() {
    return new ShizukuAdapter();
  }

  private static final class InstanceHolder {
    static final ShizukuAdapter_Factory INSTANCE = new ShizukuAdapter_Factory();
  }
}
