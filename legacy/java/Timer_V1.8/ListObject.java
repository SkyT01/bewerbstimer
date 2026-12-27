
public class ListObject {

	private final Long time;
	private final String group;
	private Boolean penalty = false;
	
	
	public ListObject(Long time, String group){
		this.time = time;
		this.group = group;
	}
	
	public Long getTime(){
		return this.time;
	}
	
	public String getGroup(){
		return this.group;
	}
	
	public Boolean getPenalty(){
		return this.penalty;
	}
	
	public void setPenalty(Boolean penalty){
		this.penalty = penalty;
	}
}
