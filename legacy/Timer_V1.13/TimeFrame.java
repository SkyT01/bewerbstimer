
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
	private static final long serialVersionUID = -377529828930330514L;
	private JLabel time = new JLabel("xx,xx", JLabel.CENTER);
	private MyTimer timer;
	private JButton pause = new JButton("Stop");
	private JButton start = new JButton("Start");
	private JLabel best = new JLabel("best: xx,xx", JLabel.CENTER);
	private JLabel mean = new JLabel("mean: xx,xx", JLabel.CENTER);
	private ListCellRenderer renderer;
	private JList<TimeObject> list;
	private DefaultListModel<TimeObject> listModel = new DefaultListModel<>();
	private String[] groups = { "rainbach_B.png", "rainbach_I.png", "rainbach_G.png", "rainbach_3.png",
			"lichtenau_1.png", "lichtenau_2.png", "Lasberg.png", "lamm_1.png", "lamm_2.png", "hoerschlag.png" };
	private int groupSel = 0;

	private int timeThreshold = 40000;

	public TimeFrame() {

		BorderLayout layout = new BorderLayout();
		this.setLayout(layout);

		timer = new MyTimer(this);
		start.addActionListener(new starts());
		pause.addActionListener(new starts());
		time.setFont(time.getFont().deriveFont(152.0f));

		list = new JList<>(listModel);

		// START CHANGE

		JButton toggleStartSound = new JButton("STARTSOUND ON ");
		toggleStartSound.setBackground(Color.GREEN);
		toggleStartSound.addActionListener(new ActionListener() {

			@Override
			public void actionPerformed(ActionEvent e) {
				timer.toggleStartSound();
				boolean status = timer.getSoundStatus();
				if (status) {
					toggleStartSound.setBackground(Color.GREEN);
					toggleStartSound.setForeground(Color.BLACK);
					toggleStartSound.setText("STARTSOUND ON ");
				} else {
					toggleStartSound.setBackground(Color.RED);
					toggleStartSound.setForeground(Color.WHITE);
					toggleStartSound.setText("STARTSOUND OFF");
				}

			}
		});

		// JButton runCantina = new JButton("Wusl");
		// runCantina.setBackground(Color.GREEN);
		// runCantina.setForeground(Color.BLACK);
		// runCantina.addActionListener(new ActionListener() {
		//
		// @Override
		// public void actionPerformed(ActionEvent e) {
		//
		// try {
		//
		// if (Desktop.isDesktopSupported()) {
		// Desktop.getDesktop().open(new File("vid/cantina.mp4"));
		// }
		//
		// } catch (IOException e1) {
		// // TODO Auto-generated catch block
		// e1.printStackTrace();
		// }
		// }
		//
		// });
		/*
		 * JButton toggleSpecial = new JButton("DIDI SPECIAL");
		 * toggleSpecial.setBackground(Color.RED);
		 * toggleSpecial.setForeground(Color.WHITE);
		 * toggleSpecial.addActionListener(new ActionListener() {
		 * 
		 * @Override public void actionPerformed(ActionEvent e) {
		 * timer.toggleSpecialSound(); boolean status =
		 * timer.getSpecialStatus(); if(status){
		 * toggleSpecial.setBackground(Color.GREEN);
		 * toggleSpecial.setForeground(Color.BLACK); toggleSpecial.setText(
		 * "DIDI SPECIAL"); }else { toggleSpecial.setBackground(Color.RED);
		 * toggleSpecial.setForeground(Color.WHITE); toggleSpecial.setText(
		 * "DIDI SPECIAL"); }
		 * 
		 * } });
		 */

		ImageIcon icon = new ImageIcon(getClass().getResource("img/OOE.png"));
		icon.setImage(icon.getImage().getScaledInstance(100, 140, Image.SCALE_DEFAULT));
		JButton switchSoundBtn = new JButton("", icon);
		// switchSoundBtn.setPreferredSize(new Dimension(80, 140));

		switchSoundBtn.setOpaque(false);
		switchSoundBtn.setContentAreaFilled(false);
		switchSoundBtn.setBorderPainted(false);
		switchSoundBtn.setFocusPainted(false);
		switchSoundBtn.addActionListener(new ActionListener() {

			@Override
			public void actionPerformed(ActionEvent e) {
				String btnText = timer.stepThroughStartSound();
				btnText = btnText.substring(0, btnText.length() - 4);
				ImageIcon icon;
				switch (btnText) {
				case "Angriffsbefehl_ooe_19":
					icon = new ImageIcon(getClass().getResource("img/OOE_klein.png"));
					icon.setImage(icon.getImage().getScaledInstance(100, 140, Image.SCALE_DEFAULT));
					switchSoundBtn.setIcon(icon);
					switchSoundBtn.setText("");
					break;
				case "Angriffsbefehl_Loeschangriff_BBL_Niedermayr_2018_v02":
					icon = new ImageIcon(getClass().getResource("img/OOE_klein.png"));
					icon.setImage(icon.getImage().getScaledInstance(100, 140, Image.SCALE_DEFAULT));
					switchSoundBtn.setIcon(icon);
					switchSoundBtn.setText("");
					break;
				case "OOE":
					icon = new ImageIcon(getClass().getResource("img/OOE_small_alt.png"));
					icon.setImage(icon.getImage().getScaledInstance(100, 140, Image.SCALE_DEFAULT));
					switchSoundBtn.setIcon(icon);
					switchSoundBtn.setText("");
					break;
				case "WKC":
					icon = new ImageIcon(getClass().getResource("img/NOE.png"));
					icon.setImage(icon.getImage().getScaledInstance(100, 140, Image.SCALE_DEFAULT));
					switchSoundBtn.setIcon(icon);
					switchSoundBtn.setText("");
					break;
				case "LUX":
					icon = new ImageIcon(getClass().getResource("img/LUX.png"));
					icon.setImage(icon.getImage().getScaledInstance(100, 140, Image.SCALE_DEFAULT));
					switchSoundBtn.setIcon(icon);
					switchSoundBtn.setText("");
					break;
				case "Lasberg":
					icon = new ImageIcon(getClass().getResource("img/Lasberg.png"));
					icon.setImage(icon.getImage().getScaledInstance(100, 140, Image.SCALE_DEFAULT));
					switchSoundBtn.setIcon(icon);
					switchSoundBtn.setText("2016");
					break;
				case "lakup-2017":
					icon = new ImageIcon(getClass().getResource("img/Lasberg.png"));
					icon.setImage(icon.getImage().getScaledInstance(100, 140, Image.SCALE_DEFAULT));
					switchSoundBtn.setIcon(icon);
					switchSoundBtn.setText("2017");
					break;
				case "Staffellauf_Start_Aktiv_2012":
					icon = new ImageIcon(getClass().getResource("img/OOE_Staffel.png"));
					icon.setImage(icon.getImage().getScaledInstance(100, 140, Image.SCALE_DEFAULT));
					switchSoundBtn.setIcon(icon);
					switchSoundBtn.setText("");
					break;
				default:
					break;
				}

				// switchSoundBtn.setText("Angriffsbefehl: " +
				// btnText.substring(0, btnText.length()-4));
			}

		});

		ImageIcon groupIcon = new ImageIcon(getClass().getResource("img/rainbach_B.png"));
		groupIcon.setImage(groupIcon.getImage().getScaledInstance(71, 100, Image.SCALE_DEFAULT));
		JButton switchGroupBtn = new JButton("", groupIcon);
		// switchSoundBtn.setPreferredSize(new Dimension(80, 140));
		switchGroupBtn.setOpaque(false);
		switchGroupBtn.setContentAreaFilled(false);
		switchGroupBtn.setBorderPainted(false);
		switchGroupBtn.setFocusPainted(false);
		switchGroupBtn.addActionListener(new ActionListener() {

			@Override
			public void actionPerformed(ActionEvent e) {
				String groupImage = stepThroughGroups();
				// btnText = btnText.substring(0, btnText.length() - 4);
				ImageIcon icon;
				icon = new ImageIcon(getClass().getResource("img/" + groupImage));
				icon.setImage(icon.getImage().getScaledInstance(71, 100, Image.SCALE_DEFAULT));
				switchGroupBtn.setIcon(icon);
				// switchSoundBtn.setText("Angriffsbefehl: " +
				// btnText.substring(0, btnText.length()-4));
			}
		});

		// JLabel clock = new JLabel();
		// clock.setFont(clock.getFont().deriveFont(100.0f));
		// JButton failure = new JButton("failure?");
		// clock2 = new JLabel("__:__");
		// clock2.setFont(clock2.getFont().deriveFont(100.0f));

		// ActionListener updateClockAction = new ActionListener() {
		// public void actionPerformed(ActionEvent e) {
		// Date d = new Date();
		// SimpleDateFormat sdf = new SimpleDateFormat("HH:mm");
		// clock.setText(sdf.format(d));
		// }
		// };

		// Timer t = new Timer(1000, updateClockAction);
		// t.start();

		JPanel topPanel = new JPanel();
		topPanel.setLayout(new BorderLayout());
		add(topPanel, BorderLayout.NORTH);
		// topPanel.add(failure, BorderLayout.CENTER);
		// topPanel.add(clock2, BorderLayout.CENTER);
		topPanel.add(time, BorderLayout.CENTER);
		topPanel.add(toggleStartSound, BorderLayout.EAST);
		topPanel.add(switchSoundBtn, BorderLayout.WEST);

		add(start, BorderLayout.LINE_START);
		add(pause, BorderLayout.LINE_END);

		JPanel bottomPanel = new JPanel();
		JScrollPane bottomScroll = new JScrollPane(bottomPanel, JScrollPane.VERTICAL_SCROLLBAR_NEVER,
				JScrollPane.HORIZONTAL_SCROLLBAR_AS_NEEDED);

		// JLabel sliderCaption = new JLabel(timeThreshold/1000+": ");
		JSlider timeSlider = new JSlider(JSlider.HORIZONTAL, 15, 60, 40);
		timeSlider.setMajorTickSpacing(5);
		timeSlider.setMinorTickSpacing(1);
		timeSlider.setPaintTicks(true);
		timeSlider.setPaintLabels(true);
		timeSlider.addChangeListener(new ChangeListener() {

			@Override
			public void stateChanged(ChangeEvent e) {
				JSlider source = (JSlider) e.getSource();
				timeThreshold = source.getValue() * 1000;
				renderer = new MyListCellRenderer(timeThreshold);
				list.setCellRenderer(renderer);
				// sliderCaption.setText(" pick time
				// threshold("+timeThreshold/1000+") ");

			}
		});

		add(bottomScroll, BorderLayout.SOUTH);
		bottomPanel.add(best);
		bottomPanel.add(mean);

		// sliderCaption.setFont(sliderCaption.getFont().deriveFont(26.0f));
		// bottomPanel.add(sliderCaption);
		bottomPanel.add(timeSlider);
		bottomPanel.add(switchGroupBtn);

		// bottomPanel.add(toggleSpecial);
		// bottomPanel.add(runCantina);

		// add(best, BorderLayout.SOUTH);

		renderer = new MyListCellRenderer(timeThreshold);
		list.setCellRenderer(renderer);
		list.setLayoutOrientation(JList.VERTICAL_WRAP);
		list.setVisibleRowCount(0);

		list.addMouseListener(new MouseAdapter() {

			Date pressedTime;
			long timeClicked;

			public void mouseClicked(MouseEvent evt) {
				JList<Long> list = (JList<Long>) evt.getSource();
				if (evt.getClickCount() == 2) {

					// Double-click detected
					int index = list.locationToIndex(evt.getPoint());
					listModel.remove(index);
					timer.removeTime(index);
					timer.updateDisplayedValues();
				} else {
					int button = evt.getButton();
					if (SwingUtilities.isRightMouseButton(evt)) {
						int index = list.locationToIndex(evt.getPoint());
						TimeObject listObj = listModel.getElementAt(index);
						listObj.setPenalty(!listObj.getPenalty());
						timer.updateDisplayedValues();
					}
				}

			}

			@Override
			public void mousePressed(MouseEvent evt) {
				pressedTime = new Date();
			}

			@Override
			public void mouseReleased(MouseEvent evt) {
				timeClicked = new Date().getTime() - pressedTime.getTime();
				if (timeClicked > 3000) {
					int index = list.locationToIndex(evt.getPoint());
					listModel.remove(index);
					timer.removeTime(index);
					timer.updateDisplayedValues();
				}
			}

		});

		JScrollPane scrollpane = new JScrollPane(list);

		add(scrollpane, BorderLayout.CENTER);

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

	public void addTimetoList(TimeObject timeObj) {
		// System.out.println(time);

		String group = groups[groupSel];
		group = group.substring(0, group.length() - 4);

		// TimeObject timeObj = new TimeObject(time, group);
		timeObj.setGroup(group);
		listModel.addElement(timeObj);
	}

	public void updateBestTime(long time) {
		String theText = String.valueOf(((Long) time / 1000) % 1000) + "," + String.valueOf(((Long) time % 1000));
		String sub = theText.substring(0, theText.length() - 1);
		sub = prepareString(sub);
		best.setText("best: " + sub);
		best.setFont(best.getFont().deriveFont(46.0f));
	}

	public void updateMeanTime(long time) {
		String theText = String.valueOf(((Long) time / 1000) % 1000) + "," + String.valueOf(((Long) time % 1000));
		String sub = theText.substring(0, theText.length() - 1);
		sub = prepareString(sub);
		mean.setText("   mean: " + sub);
		mean.setFont(mean.getFont().deriveFont(46.0f));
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

	public int getTimeThreshold() {
		return timeThreshold;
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

	private String stepThroughGroups() {
		groupSel = (++groupSel) % groups.length;
		return groups[groupSel];
	}

	// public void setStopWatch(String time){
	// clock2.setText(time);
	// }

}