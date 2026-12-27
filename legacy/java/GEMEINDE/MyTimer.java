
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
import com.pi4j.io.gpio.GpioPinDigitalOutput;
import com.pi4j.io.gpio.PinPullResistance;
import com.pi4j.io.gpio.PinState;
import com.pi4j.io.gpio.RaspiPin;
import com.pi4j.io.gpio.event.GpioPinDigitalStateChangeEvent;
import com.pi4j.io.gpio.event.GpioPinListenerDigital;

public class MyTimer implements Runnable {

	private Thread runThread;
	private boolean running = false;
	private TimeFrame timeFrame;
	private boolean complete = false;
	private boolean left = false;
	private boolean right = false;

	private enum Side {
		LEFT, RIGHT;
	};

	private final GpioController gpio;
	final GpioPinDigitalInput in_Start;
	final GpioPinDigitalInput in_IndicatorLeft;
	final GpioPinDigitalInput in_IndicatorRight;
	final GpioPinDigitalOutput out_LightLeft;
	final GpioPinDigitalOutput out_LightRight;

	
	// GPIO USAGE
	//
	// PIN13 GPIO2 OUT Lampe links
	// PIN15 GPIO3 OUT Lampe rechts
	// PIN16 GPIO4 IN Wand links
	// PIN18 GPIO5 IN Start
	// PIN22 GPIO6 IN Wand rechts
	  
	  
	 

	private int timeValid = 10;

	public MyTimer(TimeFrame timeFrame) {
		this.timeFrame = timeFrame;

		gpio = GpioFactory.getInstance();
		in_Start = gpio.provisionDigitalInputPin(RaspiPin.GPIO_05, PinPullResistance.PULL_UP);
		in_Start.setDebounce(1000);
		in_Start.addListener(new GpioPinListenerDigital() {
			@Override
			public void handleGpioPinDigitalStateChangeEvent(GpioPinDigitalStateChangeEvent event) {
				// display pin state on console
				// System.out.println(" --> GPIO PIN STATE CHANGE: " +
				// event.getPin() + " = " + event.getState());
				if (event.getState().equals(PinState.LOW)) {
					System.out.println("START - RESET ALL");
					complete = false;
					left = false;
					right = false;
					btnPressed();
				}
			}
		});

		in_IndicatorLeft = gpio.provisionDigitalInputPin(RaspiPin.GPIO_04, PinPullResistance.PULL_UP);
		in_IndicatorLeft.setDebounce(1000);
		in_IndicatorLeft.addListener(new GpioPinListenerDigital() {

			@Override
			public void handleGpioPinDigitalStateChangeEvent(GpioPinDigitalStateChangeEvent event) {
				System.out.println(" -->LEFT GPIO PIN STATE CHANGE: " + event.getPin() + " = " + event.getState());

				if (event.getState().equals(PinState.HIGH)) {
					handleFinishEvent(Side.LEFT);
				} else {
					if (event.getState().equals(PinState.LOW)) {
						handleResetEvent(Side.LEFT);
					}
				}

			}

		});

		in_IndicatorRight = gpio.provisionDigitalInputPin(RaspiPin.GPIO_06, PinPullResistance.PULL_UP);
		in_IndicatorRight.setDebounce(1000);
		in_IndicatorRight.addListener(new GpioPinListenerDigital() {

			@Override
			public void handleGpioPinDigitalStateChangeEvent(GpioPinDigitalStateChangeEvent event) {
				System.out.println(" -->RIGHT GPIO PIN STATE CHANGE: " + event.getPin() + " = " + event.getState());

				if (event.getState().equals(PinState.HIGH)) {
					handleFinishEvent(Side.RIGHT);
				} else {
					if (event.getState().equals(PinState.LOW)) {
						handleResetEvent(Side.RIGHT);
					}
				}

			}
		});

		out_LightLeft = gpio.provisionDigitalOutputPin(RaspiPin.GPIO_02, PinState.HIGH);
		out_LightRight = gpio.provisionDigitalOutputPin(RaspiPin.GPIO_03, PinState.HIGH);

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
		// f.setIconImage(ImageIO.read(new File("img/Korps.png")));
		f.getContentPane().add(t);
		f.setVisible(true);
	}

	public void startTimer() {
		running = true;
		startTimerThread();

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

	}

	public void updateDisplayedValues() {
		SwingUtilities.updateComponentTreeUI(timeFrame);
	}

	private void btnPressed() {
		if (!running) {
			startTimer();
		} else {
			stopTimer();
		}

	}

	private void handleFinishEvent(Side side) {

		switch (side) {
		case LEFT:
			System.out.println("LEFT FINISH - LIGHT ON - LEVEL LOW");
			left = true;
			out_LightLeft.setState(PinState.LOW);
			//complete = left && right;

			complete = right;
			if (complete) {
				System.out.println("COMPLETE");
				stopTimer();
			}
			break;

		case RIGHT:
			System.out.println("RIGHT FINISH - LIGHT ON - LEVEL LOW");
			right = true;
			out_LightRight.setState(PinState.LOW);
			//complete = left && right;
			complete = left;
			if (complete) {
				System.out.println("COMPLETE");
				stopTimer();
			}
			break;

		default:
			break;
		}

	}

	private void handleResetEvent(Side side) {
		switch (side) {
		case LEFT:
			System.out.println("LEFT RESET (READY) - LIGHT OFF - LEVEL HIGH");
			left = false;
			out_LightLeft.setState(PinState.HIGH);
			complete = false;
			
			break;

		case RIGHT:
			System.out.println("RIGHT RESET (READY) - LIGHT OFF - LEVEL HIGH");
			right = false;
			out_LightRight.setState(PinState.HIGH);
			complete = false;
			
			
			

			break;
		}

	}

}
