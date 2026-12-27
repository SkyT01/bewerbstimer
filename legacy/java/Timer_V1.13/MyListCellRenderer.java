import java.awt.Color;
import java.awt.Component;
import java.awt.Font;

import javax.swing.DefaultListCellRenderer;
import javax.swing.JLabel;
import javax.swing.JList;
import javax.swing.ListCellRenderer;
import javax.swing.SwingConstants;

class MyListCellRenderer implements ListCellRenderer {

	int timeThreshold = 25000;

	public MyListCellRenderer(int timeThreshold) {
		this.timeThreshold = timeThreshold;
	}

	protected DefaultListCellRenderer defaultRenderer = new DefaultListCellRenderer();

	public Component getListCellRendererComponent(JList list, Object value, int index, boolean isSelected,
			boolean cellHasFocus) {

		Font theFont = new Font("Verdana", Font.BOLD, 52);

		JLabel renderer = (JLabel) defaultRenderer.getListCellRendererComponent(list, value, index, isSelected,
				cellHasFocus);

		TimeObject listObj = (TimeObject) value;

		if ((Long) listObj.getTime() > timeThreshold) {
			// theForeground = new Color(255, 0, 0);
			renderer.setBackground(new Color(255, 0, 0));
		} else {
			// theForeground = new Color(0, 255, 0);
			renderer.setBackground(new Color(0, 255, 0));
		}

		if (listObj.getPenalty()) {
			renderer.setBackground(new Color(30, 144, 255));
		}

		// renderer.setForeground(theForeground);

		String theText = String.valueOf(((Long) listObj.getTime() / 1000) % 1000) + ","
				+ String.valueOf(((Long) listObj.getTime() % 1000));
		// String sub = " " + theText.substring(0, theText.length() - 1) + " ";
		String sub = "  " + theText.substring(0, theText.length() - 1);

		int lastIdx = sub.lastIndexOf(',');
		String decimal = sub.substring(lastIdx + 1, sub.length());
		if (decimal.equals("")) {
			sub = sub + "00 ";
		} else if (decimal.length() == 1) {
			sub = sub.substring(0, lastIdx) + ",0" + decimal + " ";
		} else {
			sub = sub + " ";
		}

		// FIXME ADD GROUP TO RECORDED TIME
//		sub = sub + prepareGroup(listObj.getGroup()) + " ";

		renderer.setHorizontalAlignment(SwingConstants.RIGHT);
		renderer.setOpaque(true);
		renderer.setText(sub);
		renderer.setFont(theFont);
		return renderer;
	}

	public void updateTimeThreshold(int threshold) {
		this.timeThreshold = threshold;
	}

	private String prepareGroup(String group) {

		String prepGroup;

		switch (group) {
		case "rainbach_B":
			prepGroup = "RainB";
			break;
		case "rainbach_I":
			prepGroup = "RainI";
			break;
		case "rainbach_G":
			prepGroup = "RainG";
			break;
		case "rainbach_3":
			prepGroup = "Rain3";
			break;
		case "lichtenau_1":
			prepGroup = "Lich1";
			break;
		case "lichtenau_2":
			prepGroup = "Lich2";
			break;	
		case "Lasberg":
			prepGroup = "Lasb";
			break;
		case "lamm_1":
			prepGroup = "Lam1";
			break;
		case "lamm_2":
			prepGroup = "Lam2";
			break;
		case "hoerschlag":
			prepGroup = "Hoer";
			break;
		default:
			prepGroup = "???";
			break;
		}

		return prepGroup;
	}
}