#include <jni.h>
#include <stdint.h>
#include <android/native_window_jni.h>
#include <android/log.h>
#include <gst/gst.h>
#include <gst/video/videooverlay.h>
typedef struct { GstElement *pipeline; GstBus *bus; ANativeWindow *window; int desired; } Session;
static Session *session(jlong ptr) { return (Session *)(intptr_t)ptr; }
#define JNI_FN(x) Java_tv_rufilm_app_VkGstPlayback_##x
JNIEXPORT jlong JNICALL JNI_FN(open)(JNIEnv *env, jclass klass, jstring uri, jobject surface) {
    (void)klass;
    if (!uri || !surface) return 0;
    Session *s = g_new0(Session,1);
    s->window = ANativeWindow_fromSurface(env,surface);
    s->pipeline = gst_element_factory_make("playbin",NULL);
    GstElement *sink = gst_element_factory_make("glimagesink",NULL);
    if (!s->window || !s->pipeline || !sink) {
        if (sink) gst_object_unref(sink);
        if (s->pipeline) gst_object_unref(s->pipeline);
        if (s->window) ANativeWindow_release(s->window);
        g_free(s); return 0;
    }
    gst_object_ref_sink(sink);
    gst_video_overlay_set_window_handle(GST_VIDEO_OVERLAY(sink),(guintptr)s->window);
    const char *u = (*env)->GetStringUTFChars(env,uri,NULL);
    if (!u) { gst_object_unref(sink); gst_object_unref(s->pipeline); ANativeWindow_release(s->window); g_free(s); return 0; }
    g_object_set(s->pipeline,"uri",u,"video-sink",sink,NULL);
    (*env)->ReleaseStringUTFChars(env,uri,u);
    gst_object_unref(sink);
    s->bus = gst_element_get_bus(s->pipeline);
    s->desired = 1;
    gst_element_set_state(s->pipeline,GST_STATE_PLAYING);
    return (jlong)(intptr_t)s;
}
JNIEXPORT jlongArray JNICALL JNI_FN(poll)(JNIEnv *env,jclass klass,jlong ptr) {
    (void)klass;
    Session *s=session(ptr);
    jlong data[5]={0,0,0,0,0};
    if (s) {
        GstMessage *m;
        while ((m=gst_bus_pop(s->bus))!=NULL) {
            if (GST_MESSAGE_TYPE(m)==GST_MESSAGE_ERROR) {
                GError *err=NULL; gchar *debug=NULL;
                gst_message_parse_error(m,&err,&debug);
                __android_log_print(ANDROID_LOG_ERROR,"RuFilmTV-DIAG","VK_GST_ERROR domain=%u code=%d",err?err->domain:0,err?err->code:0);
                g_clear_error(&err); g_free(debug); data[0]=-1;
            } else if (GST_MESSAGE_TYPE(m)==GST_MESSAGE_EOS && data[0]!=-1) data[0]=2;
            else if (GST_MESSAGE_TYPE(m)==GST_MESSAGE_BUFFERING) {
                gint percent=100; gst_message_parse_buffering(m,&percent);
                if(s->desired) gst_element_set_state(s->pipeline,percent<100?GST_STATE_PAUSED:GST_STATE_PLAYING);
            }
            gst_message_unref(m);
        }
        gint a=0,v=0; gint64 pos=0,duration=0;
        g_object_get(s->pipeline,"n-audio",&a,"n-video",&v,NULL);
        gst_element_query_position(s->pipeline,GST_FORMAT_TIME,&pos);
        gst_element_query_duration(s->pipeline,GST_FORMAT_TIME,&duration);
        data[1]=a; data[2]=v; data[3]=pos/GST_MSECOND; data[4]=duration/GST_MSECOND;
    }
    jlongArray result=(*env)->NewLongArray(env,5);
    if(result) (*env)->SetLongArrayRegion(env,result,0,5,data);
    return result;
}
JNIEXPORT void JNICALL JNI_FN(play)(JNIEnv *e,jclass k,jlong p,jboolean on) {
    (void)e;(void)k; Session *s=session(p);
    if(s){s->desired=on; gst_element_set_state(s->pipeline,on?GST_STATE_PLAYING:GST_STATE_PAUSED);}
}
JNIEXPORT void JNICALL JNI_FN(seek)(JNIEnv *e,jclass k,jlong p,jlong ms) {
    (void)e;(void)k;Session *s=session(p);
    if(s)gst_element_seek_simple(s->pipeline,GST_FORMAT_TIME,GST_SEEK_FLAG_FLUSH|GST_SEEK_FLAG_KEY_UNIT,ms*GST_MSECOND);
}
JNIEXPORT void JNICALL JNI_FN(close)(JNIEnv *e,jclass k,jlong p) {
    (void)e;(void)k;Session *s=session(p);
    if(!s)return;
    gst_element_set_state(s->pipeline,GST_STATE_NULL);
    gst_object_unref(s->bus);
    gst_object_unref(s->pipeline);
    ANativeWindow_release(s->window);g_free(s);
}
