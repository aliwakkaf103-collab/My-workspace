package com.a30.executive.services;

import android.content.Context;
import androidx.work.WorkerParameters;
import com.a30.executive.data.local.A30Database;
import com.a30.executive.data.remote.A30ApiService;
import dagger.internal.DaggerGenerated;
import dagger.internal.Provider;
import dagger.internal.QualifierMetadata;
import dagger.internal.ScopeMetadata;
import javax.annotation.processing.Generated;

@ScopeMetadata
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
public final class SyncWorker_Factory {
  private final Provider<A30ApiService> apiProvider;

  private final Provider<A30Database> dbProvider;

  private SyncWorker_Factory(Provider<A30ApiService> apiProvider,
      Provider<A30Database> dbProvider) {
    this.apiProvider = apiProvider;
    this.dbProvider = dbProvider;
  }

  public SyncWorker get(Context appContext, WorkerParameters params) {
    return newInstance(appContext, params, apiProvider.get(), dbProvider.get());
  }

  public static SyncWorker_Factory create(Provider<A30ApiService> apiProvider,
      Provider<A30Database> dbProvider) {
    return new SyncWorker_Factory(apiProvider, dbProvider);
  }

  public static SyncWorker newInstance(Context appContext, WorkerParameters params,
      A30ApiService api, A30Database db) {
    return new SyncWorker(appContext, params, api, db);
  }
}
