// Static copy for the crash and 404 screens. They must render without the
// i18n provider or any async dictionary load, so they keep their own small
// table. errorScreenCopy.test.ts keeps it equal to the full dictionaries.
export const ERROR_SCREEN_COPY = {
  ar: {
    w8NotFoundTitle: "الصفحة غير موجودة",
    w8NotFoundBody: "هذا العنوان غير موجود. تحقق من الرابط أو ارجع إلى التطبيق.",
    w8GoHome: "العودة إلى A30",
    w8ErrorTitle: "حدث خطأ ما",
    w8ErrorBody: "واجهت الصفحة خطأ غير متوقع. بياناتك بأمان. أعد التحميل للمحاولة مرة أخرى.",
    w8Reload: "إعادة التحميل",
  },
  en: {
    w8NotFoundTitle: "Page not found",
    w8NotFoundBody: "This address does not exist. Check the link, or go back to the app.",
    w8GoHome: "Back to A30",
    w8ErrorTitle: "Something went wrong",
    w8ErrorBody: "The page hit an unexpected error. Your data is safe. Reload to try again.",
    w8Reload: "Reload",
  },
} as const;
