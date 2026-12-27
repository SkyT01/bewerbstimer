
import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.text.DateFormat;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Calendar;
import java.util.Date;
import java.util.List;
import java.util.concurrent.ScheduledThreadPoolExecutor;
import java.util.concurrent.TimeUnit;

import javax.imageio.ImageIO;
import javax.sound.sampled.AudioInputStream;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.Clip;
import javax.sound.sampled.LineEvent;
import javax.sound.sampled.LineListener;
import javax.sound.sampled.LineUnavailableException;
import javax.sound.sampled.UnsupportedAudioFileException;
import javax.swing.JFrame;
import javax.swing.SwingUtilities;

import com.pi4j.io.gpio.GpioController;
import com.pi4j.io.gpio.GpioFactory;
import com.pi4j.io.gpio.GpioPinDigitalInput;
import com.pi4j.io.gpio.PinPullResistance;
import com.pi4j.io.gpio.PinState;
import com.pi4j.io.gpio.RaspiPin;
import com.pi4j.io.gpio.event.GpioPinDigitalStateChangeEvent;
import com.pi4j.io.gpio.event.GpioPinListenerDigital;

public class MyTimer implements Runnable {

	private Thread runThread;
	private boolean running = false;
	private TimeFrame timeFrame;
	private long summedTime = 0;
	private List<TimeObject> timesList;
	private boolean playStartSound = true;
	private boolean playSpecialSound = false;

	private String[] startSounds = { "Angriffsbefehl_ooe_19.wav", "Angriffsbefehl_Loeschangriff_BBL_Niedermayr_2018_v02.wav", "OOE.wav", "LUX.wav",
			"WKC.wav", "Lasberg.wav", "lakup-2017.wav", "Staffellauf_Start_Aktiv_2012.wav" };
	private int soundSel = 0;

	// private Timer stopWatch;
	// private Date startDate;

	private GoProCotroller gopro;
	private final GpioController gpio;
	final GpioPinDigitalInput startButton;

	private int timeValid = 10;

	public MyTimer(TimeFrame timeFrame) {
		this.timeFrame = timeFrame;
		timesList = new ArrayList<>();
		// this.stopWatch = new Timer(100, updateStopWatch);
		gopro = new GoProCotroller();
		//
		gpio = GpioFactory.getInstance();
		startButton = gpio.provisionDigitalInputPin(RaspiPin.GPIO_05, PinPullResistance.PULL_UP);
		startButton.setDebounce(1000);

		startButton.addListener(new GpioPinListenerDigital() {
			@Override
			public void handleGpioPinDigitalStateChangeEvent(GpioPinDigitalStateChangeEvent event) {
				// display pin state on console
				// System.out.println(" --> GPIO PIN STATE CHANGE: " +
				// event.getPin() + " = " + event.getState());
				if (event.getState().equals(PinState.LOW)) {
					btnPressed();
				}

			}

		});
	}

	public static void main(String[] args) throws IOException, InterruptedException {
		TimeFrame t = new TimeFrame();
		JFrame f = new JFrame("Zeitnehmung Bewerbsgruppe Rainbach");
		// f.setSize(800, 480);
		// f.setSize(1024, 600);
		f.setExtendedState(JFrame.MAXIMIZED_BOTH);

		// SplashWindow3 splash = new SplashWindow3("img/splash.png", f, 4000);

		f.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
		f.setLocationRelativeTo(null);
		f.setIconImage(ImageIO.read(new File("img/Korps.png")));
		f.getContentPane().add(t);
		f.setVisible(true);
	}

	public void startTimer() {
		running = true;
		startGoPro();

		if (playStartSound) {
			playSoundStartThread();
		} else {
			startTimerThread();
		}

		// startDate = new Date();
		// stopWatch.restart();
		// stopWatch.start();

	}

	public void startTimerThread() {
		runThread = new Thread(this);
		runThread.start();
	}

	public void stopTimer() {

		running = false;
		stopGoPro();

		// stopWatch.stop();

	}

	@Override
	public void run() {
		long startTime = System.currentTimeMillis();
		long endTime = 0;

		// keep showing the difference in time
		while (running) {
			endTime = System.currentTimeMillis() - startTime;
			// timeFrame.update(System.currentTimeMillis() - startTime);

			timeFrame.update(endTime);
		}

		// long endTime = System.currentTimeMillis() - startTime;

		if (endTime > timeValid * 1000) {
			TimeObject time = new TimeObject(endTime);
			timesList.add(time);
			timeFrame.addTimetoList(time);
			updateDisplayedValues();
			// timeFrame.addTimetoList(endTime);
			if (endTime < (timeFrame.getTimeThreshold() - 3000)) {
				playSpecial(Constant.TIME_GOOD);
			} else {
				if (endTime > (timeFrame.getTimeThreshold() + 3000)) {
					playSpecial(Constant.TIME_BAD);
				} else {

					if (endTime < getMeanTime()) {
						playSpecial(Constant.BAST_SOUND);
					}
				}
			}
			// generateCSV("csv/test.csv");
		}
	}

	public String stepThroughStartSound() {
		soundSel = (++soundSel) % startSounds.length;
		return startSounds[soundSel];
	}

	private void playSoundStartThread() {

		// File soundFile = new File("Angriffsbefehl-WKC.wav");
		// File soundFile = new File("Angriffsbefehl-OOE.wav");
		// File soundFile = new File("2016_Angriffsbefehl_LUX.wav");
		// File soundFile = new File("applause.wav");
		String file = "audio/" + startSounds[soundSel];
		// File soundFile = new File(startSounds[soundSel]);
		File soundFile = new File(file);
		try {
			AudioInputStream audioIn = AudioSystem.getAudioInputStream(soundFile);

			Clip clip = AudioSystem.getClip();

			clip.open(audioIn);
			clip.start();

			clip.addLineListener(new LineListener() {

				@Override
				public void update(LineEvent event) {
					if (event.getType().equals(LineEvent.Type.STOP)) {
						startTimerThread();
						if (playSpecialSound) {
							playSpecial(Constant.SPECIAL_SOUND);
						}
						clip.close();
						try {
							audioIn.close();
						} catch (IOException e) {
							// TODO Auto-generated catch block
							e.printStackTrace();
						}
					}
				}
			});

		} catch (Exception e) {
			// TODO Auto-generated catch block
			e.printStackTrace();
		}
	}

	private void playSpecial(String type) {

		String sound = "audio/applause.wav";

		if (type.equals(Constant.TIME_BAD)) {
			sound = "audio/bad.wav";
		} else if (type.equals(Constant.TIME_GOOD)) {
			sound = "audio/applause.wav";
		} else if (type.equals(Constant.SPECIAL_SOUND)) {
			sound = "audio/special.wav";
		} else if (type.equals(Constant.BAST_SOUND)) {
			sound = "audio/anton.wav";
		}

		File soundFile = new File(sound);
		try {
			AudioInputStream audioIn = AudioSystem.getAudioInputStream(soundFile);
			Clip clip = AudioSystem.getClip();
			clip.addLineListener(new LineListener() {
				@Override
				public void update(LineEvent event) {
					if (event.getType().equals(LineEvent.Type.STOP)) {
						// startTimerThread();
						clip.close();
						try {
							audioIn.close();
						} catch (IOException e) {
							// TODO Auto-generated catch block
							e.printStackTrace();
						}
					}
				}
			});
			clip.open(audioIn);
			clip.start();

		} catch (Exception e) {
			// TODO Auto-generated catch block
			e.printStackTrace();
		}
	}

	private void startGoPro() {
		final ScheduledThreadPoolExecutor executor = new ScheduledThreadPoolExecutor(1);
		executor.schedule(new Runnable() {
			@Override
			public void run() {
				// System.out.println("GOPRO started");
				gopro.startRecord();
			}
		}, 14, TimeUnit.SECONDS);
	}

	private void stopGoPro() {
		final ScheduledThreadPoolExecutor executor = new ScheduledThreadPoolExecutor(1);
		executor.schedule(new Runnable() {
			@Override
			public void run() {
				// System.out.println("GOPRO stopped");
				gopro.stopRecord();
			}
		}, 10, TimeUnit.SECONDS);
	}

	private long getMeanTime() {

		if (timesList.isEmpty())
			return 0;

		int outOfEval = 0;
		long sumOfTimes = 0;

		for (TimeObject cur : timesList) {
			if (cur.getTime() > timeValid * 1000) {
				sumOfTimes += cur.getTime();
			} else {
				outOfEval++;
			}
		}
		return sumOfTimes / (timesList.size() - outOfEval);
	}

	private long getBestTime() {

		if (timesList.isEmpty())
			return 0;

		boolean trueElement = false;

		long best = Long.MAX_VALUE;
		for (TimeObject cur : timesList) {
			if (cur.getTime() > timeValid * 1000) {
				if (cur.getPenalty() == false) {
					trueElement = true;
				}
				if (best > cur.getTime() && cur.getPenalty() == false) {
					best = cur.getTime();
				}
			}
		}

		return trueElement ? best : 0;
		// return best;
	}

	public void updateDisplayedValues() {
		timeFrame.updateBestTime(getBestTime());
		timeFrame.updateMeanTime(getMeanTime());
		SwingUtilities.updateComponentTreeUI(timeFrame);
	}

	public void removeTime(int idx) {
		timesList.remove(idx);
	}

	private void btnPressed() {
		if (!running) {
			startTimer();
		} else {
			stopTimer();
		}

	}

	// private void generateCSV(String fileName) {
	// DateFormat df = new SimpleDateFormat("dd_MM_yyyy");
	// Date today = Calendar.getInstance().getTime();
	// String strToday = df.format(today) + ".csv";
	// try {
	// FileWriter writer = new FileWriter(strToday, true);
	//
	// if (timesList.size() == 1) {
	// writer.append("Time");
	// writer.append(",");
	// writer.append("ok/fail");
	// writer.append("\n");
	// }
	//
	// writer.append(Long.toString(timesList.get(timesList.size() - 1)));
	// writer.append(",");
	// if (timesList.get(timesList.size() - 1) > timeFrame.getTimeThreshold()) {
	// writer.append("fail[" + timeFrame.getTimeThreshold() + "]");
	// } else {
	// writer.append("ok[" + timeFrame.getTimeThreshold() + "]");
	// }
	// writer.append("\n");
	// writer.flush();
	// writer.close();
	//
	// } catch (IOException e) {
	// // TODO Auto-generated catch block
	// e.printStackTrace();
	// }
	// }

	public void toggleStartSound() {
		playStartSound = !playStartSound;
	}

	public void toggleSpecialSound() {
		playSpecialSound = !playSpecialSound;
	}

	public boolean getSoundStatus() {
		return playStartSound;
	}

	public boolean getSpecialStatus() {
		return playSpecialSound;
	}

	// ActionListener updateStopWatch = new ActionListener() {
	// public void actionPerformed(ActionEvent e) {
	// Date d = new Date();
	// SimpleDateFormat sdf = new SimpleDateFormat("ss:S");
	// //clock.setText(sdf.format(d));
	// timeFrame.setStopWatch(sdf.format(d));
	// }
	// };

}