import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;

public class GoProCotroller {

	private final String shutter = "http://10.5.5.9/bacpac/SH?t=feuerwehr122&p=%01";
	private final String stop = "http://10.5.5.9/bacpac/SH?t=feuerwehr122&p=%00";
	private final String ON = "http://10.5.5.9/bacpac/PW?t=feuerwehr122&p=%01";

	public void turnOn() {

		try {
			getHTML(ON);
		} catch (Exception e) {
			// TODO Auto-generated catch block
			e.printStackTrace();
		}

	}
	
	public void startRecord(){
		try {
			getHTML(shutter);
		} catch (Exception e) {
			// TODO Auto-generated catch block
			e.printStackTrace();
		}
	}
	
	public void stopRecord(){
		try {
			getHTML(stop);
		} catch (Exception e) {
			// TODO Auto-generated catch block
			e.printStackTrace();
		}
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
