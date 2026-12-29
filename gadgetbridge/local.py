# Local packaging only (not for upstream): own app id and name, so it installs next to the regular app
import pathlib,sys
B=pathlib.Path(sys.argv[1])/'app'
f=B/'build.gradle.kts'; s=f.read_text(); a='applicationIdSuffix = ".nightly_nopebble"'; assert s.count(a)==1
f.write_text(s.replace(a,'applicationIdSuffix = ".band11face"'))
f=B/'src/nopebble/res/values/strings.xml'; s=f.read_text(); a='>@string/application_name_main_nopebble<'; assert s.count(a)==1
f.write_text(s.replace(a,'>Gadgetbridge 11A<'))
# This app only installs watchfaces: never fetch or delete activity data, never overwrite the user profile on the band
J=B/'src/main/java/nodomain/freeyourgadget/gadgetbridge/service/devices/xiaomi'
def sub(p,a,b):
    f=J/p; s=f.read_text(); assert s.count(a)==1,(p,s.count(a)); f.write_text(s.replace(a,b))
H='services/XiaomiHealthService.java'
sub(H,'''String.format("0x%08X", dataTypes));

        fetchRecordedDataToday();''','''String.format("0x%08X", dataTypes));
        LOG.warn("Activity sync is disabled in this build");''')
sub(H,'''    public void handleActivityFetchResponse(final int subtype, final byte[] recordIds) {
''','''    public void handleActivityFetchResponse(final int subtype, final byte[] recordIds) {
        if (!ACTIVITY_SYNC_ENABLED) {
            LOG.warn("Activity sync is disabled in this build");
            return;
        }
''')
sub(H,'''        lastSpo2Config = null;

        setUserInfo();
''','''        lastSpo2Config = null;

''')
sub(H,'''    @Override
    public void initialize() {''','''    private static final boolean ACTIVITY_SYNC_ENABLED = false;

    @Override
    public void initialize() {''')
sub('XiaomiPreferences.java','''return prefs.getBoolean("keep_activity_data_on_device", false);''','''return true; // local build: never delete data from the band''')
