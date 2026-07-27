from langgraph.graph import StateGraph, START, END
from src.langgraphagenticai.state.state import State
from src.langgraphagenticai.nodes.basic_chatbot_node import BasicChatbotNode
from src.langgraphagenticai.nodes.chatbot_with_tool_node import ChatbotWithToolNode
from src.langgraphagenticai.tools.search_tool import *
from src.langgraphagenticai.nodes.ai_news_node import AINewsNode
from langgraph.prebuilt import tools_condition, ToolNode


class GraphBuilder:
    def __init__(self, model):
        self.llm = model
        self.graph_builder = StateGraph(State)

    def basic_chatbot_build_graph(self):
        """
        Builds a basic chatbot graph using LangGraph,
        This method initializes a chatbot node using the "BasicChatbotNode" class and integrates it into the graph.
        The chatbot node is set as both the entry and exit point of the graph.
        """
        self.basic_chatbot_node = BasicChatbotNode(self.llm)
        self.graph_builder.add_node("chatbot",self.basic_chatbot_node.process)
        #print(f"Process: {self.basic_chatbot_node.process}")
        self.graph_builder.add_edge(START,"chatbot")
        self.graph_builder.add_edge("chatbot",END)
        print(f"Basic Chatbot Loaded")

    def chatbot_with_tools_build_graph(self):
        """
        Use tools only if question cannot be answered with LLM.
        Builds an advance chatbot graph with tool integrations using LangGraph,
        
        This method initializes a chatbot node with tool capabilities using the "ChatbotWithToolNode" class and integrates it into the graph.
        The chatbot node is set the entry of the graph.
        """
        ## Define the tool and tool node
        tools = get_tools()
        tool_node = create_tool_node(tools)

        ## Define the LLM
        llm = self.llm

        ## Defne the chatbot node
        obj_chatbot_with_tool_node = ChatbotWithToolNode(llm)
        chatbot_node = obj_chatbot_with_tool_node.create_chatbot(tools)

        ## Add nodes
        self.graph_builder.add_node("chatbot",chatbot_node)
        self.graph_builder.add_node("tools",tool_node)
        #print(f"Process: {self.basic_chatbot_node.process}")
        self.graph_builder.add_edge(START,"chatbot")
        self.graph_builder.add_conditional_edges("chatbot",tools_condition)
        self.graph_builder.add_edge("tools","chatbot")
        self.graph_builder.add_edge("chatbot",END)
        print(f"Chatbot with Tools Loaded")

    def ai_news_summarizer_graph(self):
        """
        Build an AI News Summarizer Graph to summarizer the news on the given timeframe(Daily, Weekly, Monthly),
        This initializes the {nodename} function binded with Tavily Tool to get news from Tavily, then summarize it and
        save in a markdown file. """

        ai_news_node = AINewsNode(self.llm)
        #Add the nodes

        self.graph_builder.add_node("fetch_news",ai_news_node.fetch_news)
        self.graph_builder.add_node("summarize_news",ai_news_node.summarize_news)
        self.graph_builder.add_node("save_results",ai_news_node.save_result)

        #Add the edges

        self.graph_builder.set_entry_point("fetch_news")
        self.graph_builder.add_edge("fetch_news","summarize_news")
        self.graph_builder.add_edge("summarize_news","save_results")
        self.graph_builder.add_edge("save_results",END)

        

    def setup_graph(self, usecase: str):
        """
        Sets up the graph for the selected use case.
        """
        
        if usecase== "Basic Chatbot":
            self.basic_chatbot_build_graph()
            compiled_graph = self.graph_builder.compile()

        if usecase== "Chatbot with Web":
            self.chatbot_with_tools_build_graph()
            compiled_graph = self.graph_builder.compile()

        if usecase== "AI News Summarizer":
            self.ai_news_summarizer_graph()
            compiled_graph = self.graph_builder.compile()
            
            

        return compiled_graph
