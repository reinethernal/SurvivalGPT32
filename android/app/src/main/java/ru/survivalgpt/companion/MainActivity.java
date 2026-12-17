package ru.survivalgpt.companion;
import android.Manifest;
import android.app.*;
import android.os.*;
import android.content.*;
import android.content.pm.PackageManager;
import android.provider.Settings;
import android.net.*;
import android.net.wifi.WifiNetworkSpecifier;
import android.bluetooth.*;
import android.bluetooth.le.*;
import android.webkit.*;
import android.widget.*;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import java.io.ByteArrayInputStream;
import java.nio.charset.StandardCharsets;
import java.net.HttpURLConnection;
import java.net.URL;
import org.json.JSONObject;
import java.util.*;

public class MainActivity extends Activity {
 private static final String HOME="http://192.168.4.1/", SSID="SurvivalGPT-32";
 private static final UUID SERVICE=UUID.fromString("9a9d0001-4d7b-4ce3-a851-98aa32890001"), CONFIG=UUID.fromString("9a9d0002-4d7b-4ce3-a851-98aa32890001"), STATUS=UUID.fromString("9a9d0003-4d7b-4ce3-a851-98aa32890001");
 private final Handler h=new Handler(Looper.getMainLooper()); private WebView web; private ProgressBar progress; private TextView stage, statusMeta, statusPercent, stepBle, stepWifi, stepWeb, webEmpty; private Button connect; private BluetoothAdapter bt; private BluetoothLeScanner scanner; private BluetoothGatt gatt; private BluetoothGattCharacteristic cfg,stat; private ConnectivityManager cm; private ConnectivityManager.NetworkCallback netCallback; private Network espNet; private ValueCallback<Uri[]> chooser;
 private final Map<String,BluetoothDevice> found=new LinkedHashMap<>(); private boolean scanning=false, active=false, waitingBond=false, sent=false, checking=false; private int epoch=0,offset=0,polls=0,writeTries=0; private byte[] packet; private String password="survivalgpt32"; private int channel=6;
 private String operation="AP", selectedAddress="", lastStatus="";
 private int colorInk, colorDanger, colorOk, colorMuted, colorSignal, colorInkMuted;
 private boolean local(Uri u){return "http".equals(u.getScheme())&&"192.168.4.1".equals(u.getHost())&&(u.getPort()==-1||u.getPort()==80)&&u.getUserInfo()==null;}
 private void paintStep(TextView v,int mode){
  if(v==null)return;
  if(mode==2){v.setBackgroundResource(R.drawable.bg_step_done);v.setTextColor(colorOk);}
  else if(mode==1){v.setBackgroundResource(R.drawable.bg_step_active);v.setTextColor(colorSignal);}
  else if(mode==-1){v.setBackgroundResource(R.drawable.bg_step_error);v.setTextColor(colorDanger);}
  else{v.setBackgroundResource(R.drawable.bg_step_idle);v.setTextColor(colorInkMuted);}
 }
 private void updatePipeline(int p,boolean err){
  if(err){
   if(p<25){paintStep(stepBle,-1);paintStep(stepWifi,0);paintStep(stepWeb,0);}
   else if(p<80){paintStep(stepBle,2);paintStep(stepWifi,-1);paintStep(stepWeb,0);}
   else{paintStep(stepBle,2);paintStep(stepWifi,2);paintStep(stepWeb,-1);}
   return;
  }
  if(p<=0){paintStep(stepBle,0);paintStep(stepWifi,0);paintStep(stepWeb,0);}
  else if(p<25){paintStep(stepBle,1);paintStep(stepWifi,0);paintStep(stepWeb,0);}
  else if(p<80){paintStep(stepBle,2);paintStep(stepWifi,1);paintStep(stepWeb,0);}
  else if(p<100){paintStep(stepBle,2);paintStep(stepWifi,2);paintStep(stepWeb,1);}
  else{paintStep(stepBle,2);paintStep(stepWifi,2);paintStep(stepWeb,2);}
 }
 private void setWebEmpty(boolean show){if(webEmpty!=null)webEmpty.setVisibility(show?android.view.View.VISIBLE:android.view.View.GONE);}
 private void show(int p,String s){
  progress.setProgress(p);
  if(statusPercent!=null)statusPercent.setText(p+"%");
  if(p>=100){statusMeta.setText("Готово");stage.setTextColor(colorOk);}
  else{statusMeta.setText(active?"В работе":"Статус");stage.setTextColor(colorInk);}
  stage.setText(s);
  updatePipeline(p,false);
 }
 private void releaseWifi(){if(netCallback!=null){try{cm.unregisterNetworkCallback(netCallback);}catch(Exception ignored){}netCallback=null;}espNet=null;cm.bindProcessToNetwork(null);}
 private Network findSoftApNetwork(){
  for(Network n:cm.getAllNetworks()){
   LinkProperties lp=cm.getLinkProperties(n);if(lp==null)continue;
   for(LinkAddress a:lp.getLinkAddresses()){String ip=a.getAddress().getHostAddress();if(ip!=null&&ip.startsWith("192.168.4."))return n;}
  }
  return null;
 }
 private boolean bindSoftAp(){
  if(espNet!=null){try{if(cm.getNetworkCapabilities(espNet)!=null&&cm.bindProcessToNetwork(espNet))return true;}catch(Exception ignored){}espNet=null;}
  Network n=findSoftApNetwork();if(n==null)return false;espNet=n;return cm.bindProcessToNetwork(n);
 }
 private void closeBle(){waitingBond=false;if(scanning&&scanner!=null)try{scanner.stopScan(scan);}catch(Exception ignored){}scanning=false; if(gatt!=null){BluetoothGatt old=gatt;gatt=null;try{old.disconnect();old.close();}catch(Exception ignored){}}}
 private void error(String s){int p=progress!=null?progress.getProgress():0;epoch++;active=false;checking=false;closeBle();if("AP".equals(operation)||"WIFI ON".equals(operation))releaseWifi();connect.setEnabled(true);statusMeta.setText("Ошибка");if(statusPercent!=null)statusPercent.setText("!");stage.setTextColor(colorDanger);stage.setText(s+" · повторите подключение");updatePipeline(p,true);setWebEmpty(true);}
 private void timeout(int ms,String s){int token=epoch;h.postDelayed(()->{if(active&&epoch==token)error(s);},ms);}
 private EditText styledInput(boolean passwordField){
  EditText input=new EditText(this);input.setSingleLine(true);
  input.setTextColor(colorInk);input.setHintTextColor(colorMuted);
  input.setBackgroundResource(R.drawable.bg_btn_secondary);
  input.setPadding(dp(14),dp(12),dp(14),dp(12));
  if(passwordField)input.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD);
  return input;
 }
 private int dp(int v){return Math.round(v*getResources().getDisplayMetrics().density);}
 private final BroadcastReceiver bonds=new BroadcastReceiver(){@Override public void onReceive(Context c,Intent i){BluetoothDevice d=i.getParcelableExtra(BluetoothDevice.EXTRA_DEVICE);int state=i.getIntExtra(BluetoothDevice.EXTRA_BOND_STATE,-1);if(!waitingBond||gatt==null||d==null||!d.equals(gatt.getDevice()))return;if(state==BluetoothDevice.BOND_BONDED){waitingBond=false;sendNext();}else if(state==BluetoothDevice.BOND_NONE&&i.getIntExtra(BluetoothDevice.EXTRA_PREVIOUS_BOND_STATE,-1)==BluetoothDevice.BOND_BONDING)error("Сопряжение отменено; PIN по умолчанию 0000");}};
 @Override public void onCreate(Bundle b){super.onCreate(b);setContentView(R.layout.activity_main);
  colorInk=getColor(R.color.map_ink);colorDanger=getColor(R.color.danger);colorOk=getColor(R.color.ok);colorMuted=getColor(R.color.map_muted);colorSignal=getColor(R.color.signal);colorInkMuted=getColor(R.color.ink_muted);
  cm=(ConnectivityManager)getSystemService(CONNECTIVITY_SERVICE);bt=((BluetoothManager)getSystemService(BLUETOOTH_SERVICE)).getAdapter();IntentFilter filter=new IntentFilter(BluetoothDevice.ACTION_BOND_STATE_CHANGED);if(Build.VERSION.SDK_INT>=33)registerReceiver(bonds,filter,Context.RECEIVER_EXPORTED);else registerReceiver(bonds,filter);
  connect=findViewById(R.id.connect);stage=findViewById(R.id.stage);statusMeta=findViewById(R.id.statusMeta);statusPercent=findViewById(R.id.statusPercent);progress=findViewById(R.id.progress);web=findViewById(R.id.web);webEmpty=findViewById(R.id.webEmpty);
  stepBle=findViewById(R.id.stepBle);stepWifi=findViewById(R.id.stepWifi);stepWeb=findViewById(R.id.stepWeb);
  connect.setOnClickListener(v->requestOperation("AP"));
  findViewById(R.id.wifiManual).setOnClickListener(v->startActivity(new Intent(Settings.ACTION_WIFI_SETTINGS)));
  findViewById(R.id.openWeb).setOnClickListener(v->{if(active)return;if(password==null||password.isEmpty())password="survivalgpt32";active=true;epoch++;if(bindSoftAp())verifyHttp();else wifi();});
  findViewById(R.id.wifiOn).setOnClickListener(v->requestOperation("WIFI ON"));
  findViewById(R.id.wifiOff).setOnClickListener(v->requestOperation("WIFI OFF"));
  findViewById(R.id.bleStatus).setOnClickListener(v->requestOperation("WIFI STATUS"));
  android.view.View.OnLongClickListener showMore=v->{
   android.view.View panel=findViewById(R.id.morePanel);
   if(panel!=null){
    boolean open=panel.getVisibility()!=android.view.View.VISIBLE;
    panel.setVisibility(open?android.view.View.VISIBLE:android.view.View.GONE);
    Toast.makeText(this,open?"Сервисная панель":"Панель скрыта",Toast.LENGTH_SHORT).show();
   }
   return true;
  };
  findViewById(R.id.brand).setOnLongClickListener(showMore);
  findViewById(R.id.brandMark).setOnLongClickListener(showMore);
  show(0,"Нажмите «Подключить»");
  setWebEmpty(true);
  web.setBackgroundColor(Color.TRANSPARENT);WebSettings s=web.getSettings();s.setJavaScriptEnabled(true);s.setAllowFileAccess(false);s.setAllowContentAccess(true);s.setDomStorageEnabled(false);s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);s.setGeolocationEnabled(false);s.setSupportMultipleWindows(false);
  if(Build.VERSION.SDK_INT>=21){GradientDrawable clip=new GradientDrawable();clip.setColor(Color.TRANSPARENT);clip.setCornerRadius(getResources().getDimension(R.dimen.radius_md));web.setBackground(clip);web.setClipToOutline(true);}
  web.setWebViewClient(new WebViewClient(){@Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){return !local(r.getUrl());}@Override public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest r){return local(r.getUrl())?null:new WebResourceResponse("text/plain","UTF-8",new ByteArrayInputStream(new byte[0]));}@Override public void onReceivedError(WebView v,WebResourceRequest r,WebResourceError e){if(r.isForMainFrame()&&checking)error("Нет HTTP-связи с ESP32");}@Override public void onReceivedHttpError(WebView v,WebResourceRequest r,WebResourceResponse e){if(r.isForMainFrame()&&checking)error("HTTP "+e.getStatusCode());}@Override public void onPageFinished(WebView v,String url){if(url==null||"about:blank".equals(url)){setWebEmpty(true);return;}if(checking&&HOME.equals(url)){v.evaluateJavascript("document.getElementById('status') !== null",r->{if(checking&&"true".equals(r)){checking=false;active=false;connect.setEnabled(true);if(password!=null&&!selectedAddress.isEmpty())getPreferences(MODE_PRIVATE).edit().putString("ap-"+selectedAddress,password).apply();setWebEmpty(false);show(100,"ESP32 подключена по Wi‑Fi");}});}}});
  web.setWebChromeClient(new WebChromeClient(){@Override public boolean onShowFileChooser(WebView w,ValueCallback<Uri[]> cb,FileChooserParams params){if(chooser!=null)chooser.onReceiveValue(null);chooser=cb;try{startActivityForResult(params.createIntent(),90);return true;}catch(Exception e){chooser.onReceiveValue(null);chooser=null;return false;}}});
 }
 private void requestOperation(String op){if(active)return;operation=op;permissions();}
 private void permissions(){if(bt==null){error("Bluetooth отсутствует");return;}ArrayList<String> p=new ArrayList<>();if(Build.VERSION.SDK_INT>=31){p.add(Manifest.permission.BLUETOOTH_SCAN);p.add(Manifest.permission.BLUETOOTH_CONNECT);}if(Build.VERSION.SDK_INT>=33)p.add(Manifest.permission.NEARBY_WIFI_DEVICES);else p.add(Manifest.permission.ACCESS_FINE_LOCATION);p.removeIf(x->checkSelfPermission(x)==PackageManager.PERMISSION_GRANTED);if(!p.isEmpty()){requestPermissions(p.toArray(new String[0]),10);return;}if(!bt.isEnabled()){startActivityForResult(new Intent(BluetoothAdapter.ACTION_REQUEST_ENABLE),11);return;}if("AP".equals(operation))configure();else startScan();}
 @Override public void onRequestPermissionsResult(int r,String[] p,int[] g){super.onRequestPermissionsResult(r,p,g);if(r==10){for(int x:g)if(x!=PackageManager.PERMISSION_GRANTED){error("Не выданы разрешения");return;}if(g.length>0)permissions();}}
 @Override protected void onActivityResult(int r,int c,Intent data){super.onActivityResult(r,c,data);if(r==11&&c==RESULT_OK)permissions();if(r==90&&chooser!=null){chooser.onReceiveValue(WebChromeClient.FileChooserParams.parseResult(c,data));chooser=null;}}
 private void configure(){EditText input=styledInput(false);input.setText("survivalgpt32");new AlertDialog.Builder(this).setTitle("Настройки Wi-Fi ESP32").setMessage("Пароль точки доступа по умолчанию: survivalgpt32 (12–63 латинских букв, цифр, - или _). PIN BLE: 0000. Настройка меняет пароль для всех клиентов.").setView(input).setNegativeButton("Отмена",null).setPositiveButton("Поиск BLE",(d,w)->{password=input.getText().toString();if(!password.matches("[A-Za-z0-9_-]{12,63}")){error("Некорректный пароль");return;}startScan();}).show();}
 private void startScan(){epoch++;active=true;checking=false;connect.setEnabled(false);closeBle();found.clear();show(10,"Поиск ESP32 по BLE");scanner=bt.getBluetoothLeScanner();if(scanner==null){error("BLE недоступен");return;}scanning=true;try{scanner.startScan(Collections.singletonList(new ScanFilter.Builder().setServiceUuid(new ParcelUuid(SERVICE)).build()),new ScanSettings.Builder().setScanMode(ScanSettings.SCAN_MODE_LOW_LATENCY).build(),scan);}catch(Exception e){error(e.toString());return;}int token=epoch;h.postDelayed(()->{if(!scanning||epoch!=token)return;scanner.stopScan(scan);scanning=false;if(found.isEmpty()){error("ESP32 не найдена; проверьте питание, дальность и режим сна");return;}BluetoothDevice[] devices=found.values().toArray(new BluetoothDevice[0]);String[] names=new String[devices.length];for(int i=0;i<names.length;i++)names[i]=SSID+" · "+devices[i].getAddress();new AlertDialog.Builder(this).setTitle("Выберите ESP32").setItems(names,(d,w)->open(devices[w])).setOnCancelListener(d->error("Выбор отменён")).show();},5000);}
 private final ScanCallback scan=new ScanCallback(){@Override public void onScanResult(int t,ScanResult r){h.post(()->{if(scanning)found.put(r.getDevice().getAddress(),r.getDevice());});}@Override public void onScanFailed(int code){h.post(()->error("BLE scan "+code));}};
 private boolean transientGatt(int status){return status==133||status==8||status==15||status==22||status==147;}
 // Only fall back when the full AP/ON command was ACKed (SoftAP then kills BLE on purpose).
 private boolean canFallbackWifi(){return password!=null&&password.matches("[A-Za-z0-9_-]{12,63}")&&("AP".equals(operation)||"WIFI ON".equals(operation))&&sent;}
 private void wifiManualHint(String reason){
  if(password==null||password.isEmpty())password="survivalgpt32";
  active=false;connect.setEnabled(true);
  show(75,reason);
  new AlertDialog.Builder(this).setTitle(SSID)
   .setMessage(reason+"\n\nSSID: "+SSID+"\nПароль: "+password+"\n\n1) Подключитесь к точке (без интернета — это нормально)\n2) Вернитесь и нажмите «Открыть веб»")
   .setPositiveButton("Настройки Wi‑Fi",(d,w)->startActivity(new Intent(Settings.ACTION_WIFI_SETTINGS)))
   .setNeutralButton("Повторить авто",(d,w)->{active=true;epoch++;wifi();})
   .setNegativeButton("Закрыть",null).show();
 }
 private void open(BluetoothDevice d){show(25,"Соединение GATT");offset=0;polls=0;writeTries=0;sent=false;lastStatus="";selectedAddress=d.getAddress();packet=(("AP".equals(operation)?"AP "+channel+" "+password:operation)+"\n").getBytes(StandardCharsets.US_ASCII);gatt=d.connectGatt(this,false,callback,BluetoothDevice.TRANSPORT_LE);if(gatt==null){error("GATT недоступен");return;}timeout(120000,"Истекло время настройки");}
 private void continueAfterBleDrop(){show(70,"BLE закрыт · ждём SoftAP "+SSID);radioResult("ON");}
 private final BluetoothGattCallback callback=new BluetoothGattCallback(){@Override public void onConnectionStateChange(BluetoothGatt g,int status,int state){h.post(()->{if(g!=gatt)return;if(state==BluetoothProfile.STATE_DISCONNECTED){gatt=null;try{g.close();}catch(Exception ignored){}if(canFallbackWifi()){continueAfterBleDrop();return;}
   // Last write ACK can arrive just after SoftAP kills the link.
   if(password!=null&&password.matches("[A-Za-z0-9_-]{12,63}")&&("AP".equals(operation)||"WIFI ON".equals(operation))){int token=epoch;show(68,"BLE закрыт · ждём ACK команды");h.postDelayed(()->{if(epoch!=token)return;if(canFallbackWifi())continueAfterBleDrop();else error("Команда BLE не подтверждена · SoftAP мог не подняться");},700);return;}
   error(status==0?"BLE соединение закрыто":"BLE отключён: "+status);return;}if(status!=0){error("BLE ошибка: "+status);return;}if(state==BluetoothProfile.STATE_CONNECTED){g.requestConnectionPriority(BluetoothGatt.CONNECTION_PRIORITY_HIGH);if(!g.discoverServices())error("Не удалось прочитать службы");}});}
 @Override public void onServicesDiscovered(BluetoothGatt g,int status){h.post(()->{if(g!=gatt)return;BluetoothGattService svc=g.getService(SERVICE);if(status!=0||svc==null||(cfg=svc.getCharacteristic(CONFIG))==null||(stat=svc.getCharacteristic(STATUS))==null){error("Нет службы настройки");return;}show(40,"Защищённое сопряжение: PIN 0000");if(g.getDevice().getBondState()==BluetoothDevice.BOND_BONDED)h.postDelayed(()->{if(gatt==g)sendNext();},300);else{waitingBond=true;if(g.getDevice().getBondState()!=BluetoothDevice.BOND_BONDING&&!g.getDevice().createBond())error("Не удалось начать сопряжение");}});}
 @Override public void onCharacteristicWrite(BluetoothGatt g,BluetoothGattCharacteristic c,int status){h.post(()->{if(g!=gatt&&gatt!=null)return;if(status!=0){if(gatt==null){error("GATT write при обрыве: "+status);return;}if(transientGatt(status)&&++writeTries<=8){show(45,"Повтор записи BLE ("+status+")");h.postDelayed(()->{if(gatt==g)sendNext();},450);return;}error("GATT write: "+status+"; при необходимости удалите старое сопряжение");return;}writeTries=0;offset+=Math.min(20,packet.length-offset);if(packet!=null&&offset>=packet.length)sent=true;show(45+(packet.length==0?0:20*offset/packet.length),"Передача команды BLE");if(gatt==null){if(sent)continueAfterBleDrop();return;}h.postDelayed(()->{if(gatt==g)sendNext();},80);});}
 @Override public void onCharacteristicRead(BluetoothGatt g,BluetoothGattCharacteristic c,int status){if(Build.VERSION.SDK_INT>=33)return;statusRead(g,c.getValue(),status);}
 @Override public void onCharacteristicRead(BluetoothGatt g,BluetoothGattCharacteristic c,byte[] value,int status){statusRead(g,value,status);}};
 private void statusRead(BluetoothGatt g,byte[] value,int status){String text=value==null?"":new String(value,StandardCharsets.US_ASCII).trim();h.post(()->{if(g!=gatt)return;if(status!=0){if(transientGatt(status)){show(68,"Сбой чтения BLE "+status+" · повтор");poll();return;}error("Чтение статуса BLE: "+status);return;}lastStatus=text;if("ERR".equals(text)||"BUSY".equals(text)){error("BUSY".equals(text)?"ESP32 занята обновлением или перезапуском":"ESP32 отклонила команду");return;}if("ON".equals(text)||"OFF".equals(text)){radioResult(text);return;}if("WAIT".equals(text))show(68,"ESP32 включает Wi‑Fi…");else if(!text.isEmpty())show(68,"Статус BLE: "+text);else show(68,"Ожидание статуса BLE…");poll();});}
 private void radioResult(String state){
  closeBle();show(75,"ESP32 подтвердила: Wi-Fi "+state);
  if("WIFI STATUS".equals(operation)){active=false;connect.setEnabled(true);if("OFF".equals(state)){releaseWifi();web.stopLoading();web.loadUrl("about:blank");setWebEmpty(true);}show(100,"BLE: Wi-Fi "+state);return;}
  if("WIFI OFF".equals(operation)){if(!"OFF".equals(state)){error("Wi-Fi не выключен");return;}releaseWifi();web.stopLoading();web.loadUrl("about:blank");setWebEmpty(true);active=false;connect.setEnabled(true);show(100,"Wi-Fi выключен · BLE доступен");return;}
  if(!"ON".equals(state)){error("Wi-Fi не включён");return;}
  releaseWifi();
  if("AP".equals(operation)){getPreferences(MODE_PRIVATE).edit().putString("ap-"+selectedAddress,password).apply();wifi();return;}
  password=getPreferences(MODE_PRIVATE).getString("ap-"+selectedAddress,"");
  if(password.matches("[A-Za-z0-9_-]{12,63}")){wifi();return;}
  EditText input=styledInput(true);
  new AlertDialog.Builder(this).setTitle("Wi-Fi включён").setMessage("Введите ранее заданный пароль ESP32. Пароль на плате не изменится.").setView(input).setPositiveButton("Подключиться",(d,w)->{password=input.getText().toString();if(!password.matches("[A-Za-z0-9_-]{12,63}")){error("Некорректный пароль; Wi-Fi на ESP32 остаётся включён");return;}wifi();}).setNegativeButton("Только включить",(d,w)->{active=false;connect.setEnabled(true);show(100,"Wi-Fi включён · без подключения");}).setOnCancelListener(d->{active=false;connect.setEnabled(true);show(100,"Wi-Fi включён · без подключения");}).show();
 }
 private void sendNext(){if(gatt==null)return;if(offset>=packet.length){if(!sent){sent=true;show(68,"Ожидание подтверждения ESP32");h.postDelayed(()->{if(gatt!=null)poll();},700);}return;}cfg.setWriteType(BluetoothGattCharacteristic.WRITE_TYPE_DEFAULT);cfg.setValue(Arrays.copyOfRange(packet,offset,Math.min(packet.length,offset+20)));if(!gatt.writeCharacteristic(cfg)){if(++writeTries<=8){h.postDelayed(()->{if(gatt!=null)sendNext();},450);return;}error("Не удалось отправить BLE-пакет");}}
 private void poll(){if(++polls>120){if(canFallbackWifi()){show(70,"Нет BLE-статуса · пробуем Wi‑Fi");radioResult("ON");return;}error("ESP32 не подтвердила настройки"+(lastStatus.isEmpty()?"":" · статус "+lastStatus));return;}int token=epoch;h.postDelayed(()->{if(epoch!=token||gatt==null)return;if(!gatt.readCharacteristic(stat)){show(68,"Очередь BLE занята · повтор");poll();}},700);}
 private void verifyHttp(){
  show(90,"Проверка HTTP API");
  if(!bindSoftAp()){wifiManualHint("Телефон не в сети SoftAP (трафик ушёл не на ESP32)");return;}
  int token=epoch;
  final Network net=espNet;
  new Thread(()->{
   HttpURLConnection c=null;
   try{
    URL url=new URL(HOME+"api/status");
    // Open via SoftAP Network so mobile data cannot steal the route.
    c=(HttpURLConnection)(net!=null?net.openConnection(url):url.openConnection());
    c.setInstanceFollowRedirects(false);c.setConnectTimeout(8000);c.setReadTimeout(8000);
    if(c.getResponseCode()!=200)throw new Exception("HTTP "+c.getResponseCode());
    java.io.InputStream in=c.getInputStream();java.io.ByteArrayOutputStream buf=new java.io.ByteArrayOutputStream();
    byte[] b=new byte[512];int n;while((n=in.read(b))!=-1){if(buf.size()+n>4096)throw new Exception("Ответ слишком большой");buf.write(b,0,n);}in.close();
    // Version-agnostic: only require the stable /api/status JSON shape.
    JSONObject j=new JSONObject(buf.toString("UTF-8"));
    if(!j.has("version")||j.optString("version","").trim().isEmpty())throw new Exception("Нет поля version в /api/status");
    if(!j.has("parameters"))throw new Exception("Нет поля parameters в /api/status");
    h.post(()->{if(epoch!=token)return;cm.bindProcessToNetwork(net);checking=true;web.loadUrl(HOME);});
   }catch(Exception e){h.post(()->{if(epoch==token)wifiManualHint("HTTP к ESP32 недоступен: "+e.getMessage());});}
   finally{if(c!=null)c.disconnect();}
  }).start();
  timeout(20000,"HTTP-интерфейс не загрузился");
 }
 private void wifi(){if(password==null||password.isEmpty())password="survivalgpt32";if(Build.VERSION.SDK_INT<29){wifiManualHint("Подключите Wi‑Fi вручную");return;}
  // Keep existing SoftAP binding if already joined manually.
  if(bindSoftAp()){show(85,"Уже в SoftAP · проверка HTTP");verifyHttp();return;}
  if(netCallback!=null){try{cm.unregisterNetworkCallback(netCallback);}catch(Exception ignored){}netCallback=null;}
  show(80,"Ждём точку "+SSID+"…");
  int token=epoch;
  h.postDelayed(()->{
   if(epoch!=token)return;
   show(82,"Подтвердите Wi‑Fi без интернета");
   try{
    WifiNetworkSpecifier spec=new WifiNetworkSpecifier.Builder().setSsid(SSID).setWpa2Passphrase(password).build();
    NetworkRequest req=new NetworkRequest.Builder()
     .addTransportType(NetworkCapabilities.TRANSPORT_WIFI)
     .removeCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
     .addCapability(NetworkCapabilities.NET_CAPABILITY_NOT_RESTRICTED)
     .setNetworkSpecifier(spec).build();
    netCallback=new ConnectivityManager.NetworkCallback(){
     @Override public void onAvailable(Network n){h.post(()->{if(netCallback!=this)return;espNet=n;if(!cm.bindProcessToNetwork(n)){wifiManualHint("Не удалось привязать SoftAP");return;}show(90,"Wi‑Fi SoftAP привязан");verifyHttp();});}
     @Override public void onUnavailable(){h.post(()->{if(netCallback==this){netCallback=null;wifiManualHint("Автоподключение к Wi‑Fi не удалось");}});}
     @Override public void onLost(Network n){h.post(()->{if(netCallback==this&&n.equals(espNet)){espNet=null;if(!active)error("Wi‑Fi SoftAP потерян");}});}
    };
    cm.requestNetwork(req,netCallback,60000);
   }catch(Exception e){wifiManualHint("Wi‑Fi: "+e.getMessage());}
  },1500);}
 @Override protected void onDestroy(){epoch++;active=false;closeBle();releaseWifi();unregisterReceiver(bonds);if(chooser!=null)chooser.onReceiveValue(null);web.stopLoading();web.destroy();super.onDestroy();}
}
