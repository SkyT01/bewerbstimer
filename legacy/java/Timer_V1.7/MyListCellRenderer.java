import java.awt.Color;
import java.awt.Component;
import java.awt.Font;

import javax.swing.DefaultListCellRenderer;
import javax.swing.JLabel;
import javax.swing.JList;
import javax.swing.ListCellRenderer;
import javax.swing.SwingConstants;

class MyListCellRenderer implements ListCellRenderer{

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

		if ((Long) value > timeThreshold) {
			// theForeground = new Color(255, 0, 0);
			renderer.setBackground(new Color(255, 0, 0));
		} else {
			// theForeground = new Color(0, 255, 0);
			renderer.setBackground(new Color(0, 255, 0));
		}

		// renderer.setForeground(theForeground);

		String theText = String.valueOf(((Long) value / 1000) % 1000) + "," + String.valueOf(((Long) value % 1000));
		// String sub = " " + theText.substring(0, theText.length() - 1) + " ";
		String sub = "  " + theText.substring(0, theText.length() - 1);

		int lastIdx = sub.lastIndexOf(',');
		String decimal = sub.substring(lastIdx + 1, sub.length());
		if (decimal.equals("")) {
			sub = sub + "00  ";
		} else if (decimal.length() == 1) {
			sub = sub.substring(0, lastIdx) + ",0" + decimal + "  ";
		} else {
			sub = sub + "  ";
		}

		renderer.setHorizontalAlignment(SwingConstants.RIGHT);
		renderer.setOpaque(true);
		renderer.setText(sub);
		renderer.setFont(theFont);
		return renderer;
	}

	public void updateTimeThreshold(int threshold) {
		this.timeThreshold = threshold;
	}
}