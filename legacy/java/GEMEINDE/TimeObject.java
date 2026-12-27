
public class TimeObject {

	private final Long time;
	private  String group;
	private Boolean penalty = false;
	
	
	public TimeObject(Long time){
		this.time = time;
		
	}
	
	
	
	public Long getTime(){
		return this.time;
	}
	
	public String getGroup(){
		return this.group;
	}
	
	public void setGroup(String group){
		this.group = group;
	}
	
	public Boolean getPenalty(){
		return this.penalty;
	}
	
	public void setPenalty(Boolean penalty){
		this.penalty = penalty;
	}
}
