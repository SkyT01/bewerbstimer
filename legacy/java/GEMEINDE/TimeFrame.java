
import java.awt.BorderLayout;
import java.awt.Color;
import java.awt.Desktop;
import java.awt.Dimension;
import java.awt.FlowLayout;
import java.awt.GridLayout;
import java.awt.Image;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;
import java.awt.event.MouseAdapter;
import java.awt.event.MouseEvent;
import java.io.File;
import java.io.IOException;
import java.text.SimpleDateFormat;
import java.util.Date;

import javax.swing.DefaultListModel;
import javax.swing.ImageIcon;
import javax.swing.JButton;
import javax.swing.JLabel;
import javax.swing.JList;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JSlider;
import javax.swing.ListCellRenderer;
import javax.swing.SwingUtilities;
import javax.swing.event.ChangeEvent;
import javax.swing.event.ChangeListener;
import javax.swing.Timer;

public class TimeFrame extends JPanel {
	/**
	 * 
	 */
	private static final long serialVersionUID = -3775429828930330514L;
	private JLabel time = new JLabel("xx,xx", JLabel.CENTER);
	private MyTimer timer;
	private JButton pause = new JButton("Stop");
	private JButton start = new JButton("Start");
//	private JButton left = new JButton("");
//	private JButton right = new JButton("");

	private ListCellRenderer renderer;

	public TimeFrame() {

		BorderLayout layout = new BorderLayout();
		this.setLayout(layout);

		timer = new MyTimer(this);
		start.addActionListener(new starts());
		pause.addActionListener(new starts());
		time.setFont(time.getFont().deriveFont(300.0f));

		JPanel topPanel = new JPanel();
		topPanel.setLayout(new BorderLayout());
		add(topPanel, BorderLayout.NORTH);
		
		
//		left.setBackground(Color.green);
//		left.setPreferredSize(new Dimension(150, 150));
//		right.setBackground(Color.red);
//		right.setPreferredSize(new Dimension(150, 150));
//		
//		topPanel.add(left, BorderLayout.WEST);
//		topPanel.add(right, BorderLayout.EAST);
		
		
		
		
		add(time, BorderLayout.CENTER);

		add(start, BorderLayout.LINE_START);
		add(pause, BorderLayout.LINE_END);

	}

	public void update(long dT) {
		// convert milliseconds
		// time.setText(String.valueOf((dT / 1000) % 1000) + "," +
		// String.valueOf((dT % 1000)));

		String theText = String.valueOf(((Long) dT / 1000) % 1000) + "," + String.valueOf(((Long) dT % 1000));
		String sub = theText.substring(0, theText.length() - 1);
		// String padded = new String(new char[5 - sub.length()]).replace('\0',
		// '0') + sub;

		sub = prepareString(sub);
		time.setText("  " + sub);

	}

	public class starts implements ActionListener {
		public void actionPerformed(ActionEvent event) {
			if (event.getSource() == start) {
				timer.startTimer();
			} else {
				timer.stopTimer();
			}
		}
	}

	public String prepareString(String toPrep) {

		String preped = null;
		int lastIdx = toPrep.lastIndexOf(',');
		String decimal = toPrep.substring(lastIdx + 1, toPrep.length());
		if (decimal.equals("")) {
			preped = toPrep + "00  ";
		} else if (decimal.length() == 1) {
			preped = toPrep.substring(0, lastIdx) + ",0" + decimal + "  ";
		} else {
			preped = toPrep + "  ";
		}
		return preped;
	}
	


}
