import java.io.BufferedReader;
import java.io.BufferedWriter;
import java.io.IOException;
import java.io.InputStreamReader;
import java.io.OutputStreamWriter;
import java.io.PrintWriter;
import java.net.HttpURLConnection;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.MalformedURLException;
import java.net.NetworkInterface;
import java.net.ProtocolException;
import java.net.Proxy;
import java.net.Socket;
import java.net.SocketException;
import java.net.URL;
import java.net.URLConnection;
import java.util.Enumeration;

public class GoProCotroller {

	private final String shutter = "http://10.5.5.9/bacpac/SH?t=feuerwehr122&p=%01";
	private final String stop = "http://10.5.5.9/bacpac/SH?t=feuerwehr122&p=%00";
	private final String ON = "http://10.5.5.9/bacpac/PW?t=feuerwehr122&p=%01";
	Socket soc;

	public void turnOn() {

		try {
			getHTML(ON);
		} catch (Exception e) {
			// TODO Auto-generated catch block
			e.printStackTrace();
		}

	}

	public void startRecord() {
		try {
			getHTML(shutter);
			// socketHTML(shutter);
//			startRecordSocket(shutter);
		} catch (Exception e) {
			// TODO Auto-generated catch block
			e.printStackTrace();
		}
	}

	public void stopRecord() {
		try {
			getHTML(stop);
		} catch (Exception e) {
			// TODO Auto-generated catch block
			e.printStackTrace();
		}
	}

	public String startRecordSocket(String urlToRead) throws IOException {

		StringBuilder result = new StringBuilder();
		URL url = new URL(urlToRead);
		
		
//		InetAddress favourateAddr = InetAddress(byte[] {1,2,3,4}); // 1.2.3.4 is the ip address of the NIC you want to use
//
//		yourHTTPConnObj.setLocalAddress(favourateAddr);
		
		byte[] ipAddr = new byte[]{10, 5, 5, 109};
		

		Proxy proxy = new Proxy(Proxy.Type.DIRECT, 
			    new InetSocketAddress( 
			        InetAddress.getByAddress(
			            ipAddr), 80));
		HttpURLConnection conn = (HttpURLConnection) url.openConnection(proxy);
		
		
		
		//HttpURLConnection conn = (HttpURLConnection) url.openConnection();
		conn.setRequestMethod("GET");
		BufferedReader rd = new BufferedReader(new InputStreamReader(conn.getInputStream()));
		String line;
		while ((line = rd.readLine()) != null) {
			result.append(line);
		}
		rd.close();
		return result.toString();

	}

	public static String getHTML(String urlToRead) throws Exception {
		StringBuilder result = new StringBuilder();
		URL url = new URL(urlToRead);
		HttpURLConnection conn = (HttpURLConnection) url.openConnection();
		conn.setRequestMethod("GET");
		BufferedReader rd = new BufferedReader(new InputStreamReader(conn.getInputStream()));
		String line;
		while ((line = rd.readLine()) != null) {
			result.append(line);
		}
		rd.close();
		return result.toString();
	}
}
